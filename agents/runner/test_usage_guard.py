import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

import usage_guard as guard

CLAUDE = """You are currently using your subscription

Current session: 15% used · 4h 30m of 5h · resets Dec 14, 7:20pm
Current week (all models): 31% used · day 6 of 7 · resets Dec 16, 4am

  56%  Start fresh when you switch tasks
"""


def event(stamp, primary, secondary=None, limit_id='codex'):
    def window(value):
        return value and {'used_percent': value[0], 'resets_at': value[1]}
    return json.dumps({'timestamp': stamp, 'payload': {'type': 'token_count', 'rate_limits': {
        'limit_id': limit_id, 'primary': window(primary), 'secondary': window(secondary)}}}) + '\n'


class Readings(unittest.TestCase):
    def test_claude_reads_only_the_current_windows(self):
        self.assertEqual(guard.parse_claude(CLAUDE), {'session': 15.0, 'week (all models)': 31.0})

    def test_claude_without_numbers_is_unknown(self):
        with self.assertRaises(guard.UsageUnknown):
            guard.parse_claude('Please sign in')
        with self.assertRaises(guard.UsageUnknown):
            guard.parse_claude('Current session: 15% used')

    def test_claude_rejects_a_reading_that_ran_as_a_prompt(self):
        self.assertEqual(guard.parse_claude_result(json.dumps({'num_turns': 0, 'result': CLAUDE}))['session'], 15)
        for text in (json.dumps({'num_turns': 1, 'result': CLAUDE}), 'not json', '[]'):
            with self.assertRaises(guard.UsageUnknown):
                guard.parse_claude_result(text)

    def read(self, *lines, now=100):
        with tempfile.TemporaryDirectory() as root:
            Path(root, 'a.jsonl').write_text(''.join(lines), encoding='utf-8')
            return guard.read_codex(Path(root), now)

    def test_codex_uses_the_newest_reading_and_ignores_null_windows(self):
        self.assertEqual(self.read(
            event('2026-01-01T02', (61, 200), (20, 900)),
            event('2026-01-01T01', (5, 200), (5, 900)),
            event('2026-01-01T03', (1, 200), (1, 900), 'premium'),
            event('2026-01-01T04', (2, 200)), event('2026-01-01T05', None)), {'5h': 61, 'week': 20})

    def test_codex_window_that_was_reset_counts_as_zero(self):
        self.assertEqual(self.read(event('2026-01-01T01', (97, 99), (50, 900))), {'5h': 0.0, 'week': 50})

    def test_codex_skips_a_half_written_line(self):
        self.assertEqual(self.read(event('1', (9, 200), (3, 900)), '{"rate_limits":'), {'5h': 9, 'week': 3})

    def test_codex_without_a_reading_is_unknown(self):
        with self.assertRaises(guard.UsageUnknown):
            self.read('{}\n')


class Limit(unittest.TestCase):
    def test_limit_is_reached_at_exactly_the_percentage_in_any_window(self):
        self.assertIsNone(guard.reached({'codex': {'5h': 59.9, 'week': 10}}, 60))
        self.assertIn('codex week 60%', guard.reached({'codex': {'5h': 1, 'week': 60}}, 60))
        self.assertIn('claude session 75%', guard.reached({'codex': {'5h': 1}, 'claude': {'session': 75}}, 60))


class StopAt(unittest.TestCase):
    def test_deadline_is_the_next_time_of_day(self):
        import datetime as dt
        evening = dt.datetime(2026, 12, 14, 18, 0)
        self.assertEqual(guard.next_time('05:00', evening), dt.datetime(2026, 12, 15, 5, 0))
        self.assertEqual(guard.next_time('05:00', dt.datetime(2026, 12, 15, 4, 30)), dt.datetime(2026, 12, 15, 5, 0))
        self.assertEqual(guard.next_time('05:00', dt.datetime(2026, 12, 15, 5, 0)), dt.datetime(2026, 12, 16, 5, 0))

    def test_rejects_a_bad_time(self):
        for text in ('5', '25:00', '05:60', 'x'):
            with self.assertRaises(ValueError):
                guard.next_time(text)

    def test_stops_the_command_at_the_deadline(self):
        started = time.monotonic()
        code = guard.run([sys.executable, '-c', 'import time; time.sleep(30)'], 100, 0.1,
                         lambda: {'codex': {'5h': 1}}, deadline=time.time() + 0.5)
        self.assertEqual(code, guard.STOPPED)
        self.assertLess(time.monotonic() - started, 10)

    def test_does_not_start_past_the_deadline(self):
        with mock.patch.object(guard.subprocess, 'Popen') as popen:
            self.assertEqual(guard.run(['x'], 100, 1, lambda: {'codex': {'5h': 1}}, deadline=time.time() - 1),
                             guard.STOPPED)
        popen.assert_not_called()

    def test_command_line_passes_the_stop_time(self):
        with mock.patch.object(guard, 'run', return_value=0) as run, \
                mock.patch.object(guard, 'next_time', return_value=guard.datetime.datetime(2030, 1, 1, 5)) as at:
            guard.main(['run', '--stop-at', '05:00', '--', 'x'])
        at.assert_called_once_with('05:00')
        self.assertEqual(run.call_args.kwargs['deadline'], guard.datetime.datetime(2030, 1, 1, 5).timestamp())


class Run(unittest.TestCase):
    def test_does_not_start_over_the_limit(self):
        with mock.patch.object(guard.subprocess, 'Popen') as popen:
            self.assertEqual(guard.run(['x'], 60, 1, lambda: {'codex': {'5h': 60}}), guard.STOPPED)
        popen.assert_not_called()

    def test_does_not_start_when_usage_is_unknown(self):
        def unknown():
            raise guard.UsageUnknown('no reading')
        with mock.patch.object(guard.subprocess, 'Popen') as popen:
            self.assertEqual(guard.run(['x'], 60, 1, unknown), guard.STOPPED)
        popen.assert_not_called()

    def test_returns_the_command_exit_code(self):
        self.assertEqual(guard.run([sys.executable, '-c', 'raise SystemExit(7)'], 60, 0.1,
                                   lambda: {'codex': {'5h': 1}}), 7)

    def test_keeps_the_exit_code_when_the_command_ends_during_a_check(self):
        readings = iter([1, 60])

        def read():
            value = next(readings)
            time.sleep(1 if value == 60 else 0)
            return {'codex': {'5h': value}}
        self.assertEqual(guard.run([sys.executable, '-c', 'import time; time.sleep(.5); raise SystemExit(7)'],
                                   60, 0.1, read), 7)

    def test_codex_only_never_reads_claude(self):
        with mock.patch.object(guard, 'read_codex', return_value={'5h': 1}), \
                mock.patch.object(guard, 'read_claude', side_effect=AssertionError('read claude')):
            self.assertEqual(guard.read_all(['codex']), {'codex': {'5h': 1}})

    def test_command_line_passes_the_agents_to_watch(self):
        with mock.patch.object(guard, 'run', return_value=0) as run:
            guard.main(['run', '--agents', 'codex', '--', 'x'])
        self.assertEqual(run.call_args.args[:3], (['x'], 60, 60))
        with mock.patch.object(guard, 'read_codex', return_value={'5h': 61}), \
                mock.patch.object(guard, 'read_claude', side_effect=AssertionError('read claude')):
            self.assertEqual(run.call_args.kwargs['read'](), {'codex': {'5h': 61}})

    def test_command_line_splits_at_the_first_double_dash(self):
        with mock.patch.object(guard, 'run', return_value=0) as run:
            guard.main(['run', '--limit', '50', '--', 'codex', '--limit', '9', '--', 'x'])
        self.assertEqual(run.call_args.args[:3], (['codex', '--limit', '9', '--', 'x'], 50, 60))

    def test_stops_the_whole_process_tree_at_the_limit(self):
        with tempfile.TemporaryDirectory() as root:
            beat = Path(root, 'beat')
            child = f"import time\nwhile True:\n open({str(beat)!r}, 'a').write('x'); time.sleep(.05)"
            parent = f'import subprocess, sys; subprocess.run([sys.executable, "-c", {child!r}])'
            code = guard.run([sys.executable, '-c', parent], 60, 0.2,
                             lambda: {'codex': {'5h': 60 if beat.exists() else 1}})
            self.assertEqual(code, guard.STOPPED)
            time.sleep(0.3)
            size = beat.stat().st_size
            time.sleep(0.3)
            self.assertEqual(beat.stat().st_size, size)


if __name__ == '__main__':
    unittest.main()
