"""Tests of with-ram.py (T652), with a memory of their own: a file in place of /proc/meminfo.

    cd agents && python3 -m unittest test_with_ram
"""
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / 'with-ram.py'


class Base(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix='with-ram-')
        self.addCleanup(folder.cleanup)
        self.top = Path(folder.name)
        self.free(20)
        self.env = {k: v for k, v in os.environ.items() if not k.startswith('WARLORDS_RAM')}
        self.env.update(WARLORDS_RAM_MEMINFO=str(self.top / 'meminfo'), WARLORDS_RAM_DIR=str(self.top / 'state'))

    def free(self, gb):
        new = self.top / 'new'
        new.write_text(f'MemTotal: {32 << 20} kB\nMemFree: 1 kB\nMemAvailable: {int(gb * (1 << 20))} kB\n')
        new.replace(self.top / 'meminfo')

    def start(self, *args, **env):
        child = subprocess.Popen([sys.executable, str(SCRIPT), *args], env={**self.env, **env}, text=True,
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.addCleanup(lambda: (child.poll() is None and child.kill(), child.communicate()))
        return child

    def run_it(self, *args, **env):
        child = self.start(*args, **env)
        out, err = child.communicate(timeout=20)
        return child.returncode, out, err

    def until(self, test):
        for _ in range(200):
            if test():
                return
            time.sleep(0.05)
        self.fail('it did not happen')


class WithRam(Base):
    def test_runs_when_there_is_room_and_gives_the_exit_code(self):
        code, out, err = self.run_it('8', '--', 'sh', '-c', 'echo done; exit 3')
        self.assertEqual((code, out), (3, 'done\n'))
        self.assertIn('peak', err)

    def test_no_room_does_not_run_and_ends_with_75(self):
        self.free(5)
        code, out, err = self.run_it('8', '--wait', '0', '--', 'echo', 'done')
        self.assertEqual((code, out), (75, ''))
        self.assertIn('20 minutes', err)

    def test_the_margin_stays_free(self):
        self.free(9)
        self.assertEqual(self.run_it('8', '--wait', '0', '--', 'true')[0], 75)

    def test_waits_until_there_is_room(self):
        self.free(5)
        child = self.start('8', '--wait', '1', '--every', '0.1', '--', 'echo', 'done')
        time.sleep(0.6)
        self.assertIsNone(child.poll())
        self.free(20)
        self.assertEqual(child.communicate(timeout=10)[0], 'done\n')

    def test_what_another_one_took_but_does_not_use_yet_counts(self):
        started = self.top / 'started'
        first = self.start('10', '--', 'sh', '-c', f'touch {started}; exec sleep 30')
        self.until(started.exists)
        self.assertEqual(self.run_it('10', '--wait', '0', '--', 'true')[0], 75)
        self.assertEqual(self.run_it('4', '--wait', '0', '--', 'true')[0], 0)
        first.send_signal(signal.SIGTERM)
        first.communicate(timeout=10)
        self.assertEqual(self.run_it('10', '--wait', '0', '--', 'true')[0], 0)

    def test_a_reservation_of_a_dead_one_does_not_count(self):
        started = self.top / 'started'
        first = self.start('10', '--', 'sh', '-c', f'touch {started}; exec sleep 3')
        self.until(started.exists)
        first.kill()
        first.wait()
        self.assertEqual(self.run_it('10', '--wait', '0', '--', 'true')[0], 0)

    def test_two_at_once_only_one_gets_in(self):
        children = [self.start('12', '--wait', '0', '--', 'sleep', '2') for _ in range(4)]
        for child in children:
            child.communicate(timeout=20)
        self.assertEqual(sorted(c.returncode for c in children), [0, 75, 75, 75])

    def test_stopping_it_stops_the_command(self):
        pid = self.top / 'pid'
        child = self.start('8', '--', 'sh', '-c', f'echo $$ > {pid}; exec sleep 30')
        self.until(lambda: pid.exists() and pid.read_text().strip())
        child.send_signal(signal.SIGTERM)
        child.communicate(timeout=10)
        with self.assertRaises(ProcessLookupError):
            os.kill(int(pid.read_text()), 0)

    def test_inside_another_one_it_only_runs(self):
        self.free(1)
        self.assertEqual(self.run_it('8', '--wait', '0', '--', 'true', WARLORDS_RAM_HELD='1')[0], 0)
        self.free(20)
        inner = [sys.executable, str(SCRIPT), '18', '--wait', '0', '--', 'echo', 'in']
        self.assertEqual(self.run_it('10', '--', *inner)[:2], (0, 'in\n'))

    def test_more_than_the_machine_has_is_an_error_at_once(self):
        self.assertEqual(self.run_it('40', '--', 'true')[0], 2)

    def test_names_of_jobs_and_wrong_ones(self):
        self.assertEqual(self.run_it('blender', '--check')[0], 0)
        self.free(3)
        self.assertEqual(self.run_it('blender', '--check')[0], 75)
        for wrong in ('blendr', '-1', 'nan', '0'):
            self.assertEqual(self.run_it(wrong, '--check')[0], 2, wrong)

    def test_unknown_command(self):
        self.assertEqual(self.run_it('1', '--', 'no-such-command-here')[0], 127)


class UnrealScripts(Base):
    """The scripts that start Unreal ask first. A copy of them, with an engine that only writes down how it was called."""

    def setUp(self):
        super().setUp()
        scripts, root = self.top / 'unreal/scripts', SCRIPT.parent.parent
        scripts.mkdir(parents=True)
        for each in (root / 'unreal/scripts').glob('*.sh'):
            shutil.copy(each, scripts)
        (self.top / 'agents').mkdir()
        shutil.copy(SCRIPT, self.top / 'agents')
        maps = self.top / 'unreal/WarlordsSpike/Content/Warlords/Maps'
        maps.mkdir(parents=True)
        for each in ('L_Match', 'L_Field'):
            (maps / f'{each}.umap').touch()
        engine = self.top / 'engine/Engine/Binaries/Linux/UnrealEditor'
        engine.parent.mkdir(parents=True)
        engine.write_text(f'#!/bin/sh\necho "$UE_STEPS" > {self.top}/called\necho LogPython: HEADLESS DONE\n')
        engine.chmod(0o755)
        git = {**{k: v for k, v in self.env.items() if not k.startswith('GIT_')}, 'GIT_CONFIG_GLOBAL': '/dev/null'}
        for each in (['init', '-q'], ['-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-q', '--allow-empty', '-m', 'start']):
            subprocess.run(['git', *each], cwd=self.top, env=git, check=True)
        self.env.update(UE_ROOT=str(self.top / 'engine'), UE_LOG=str(self.top / 'log'), WARLORDS_RAM_WAIT='0')

    def script(self, name, *args, **env):
        done = subprocess.run(['bash', name, *args], cwd=self.top / 'unreal/scripts', env={**self.env, **env}, text=True,
                              capture_output=True, timeout=20)
        return done.returncode, done.stderr

    def test_without_room_none_starts(self):
        self.free(3)
        out = str(self.top / 'out')
        for call, gb in ((('headless.sh', 'a.py'), 8), (('capture_look.sh', out), 8), (('check_hud.sh', out), 8),
                         (('check_voices.sh', out), 8), (('launch_editor.sh',), 8), (('play_match.sh', '--check', out), 8),
                         (('play_battle.sh', '50', '2', '--run'), 4), (('play_matches.sh', '1'), 4), (('build_and_test.sh',), 22),
                         (('build_and_test.sh', 'Warlords.Game'), 22), (('build_and_test.sh', 'Warlords.Rules+Warlords.Game.Hud'), 22),
                         (('build_and_test.sh', 'Warlords.Game.Hud.Screen.EyrieUpgrade'), 12)):
            with self.subTest(call):
                code, err = self.script(*call)
                self.assertEqual(code, 75, err)
                self.assertIn(f'it needs {gb} GB', err)
        self.assertIn('it needs 12 GB', self.script('play_matches.sh', '9', JOBS='3')[1])
        self.assertFalse((self.top / 'called').exists())

    def test_with_room_it_runs_with_its_arguments(self):
        code, err = self.script('headless.sh', 'a.py --one two', 'b.py')
        self.assertEqual(code, 0, err)
        self.assertRegex((self.top / 'called').read_text(), r'/a\.py --one two\n.*/b\.py')

    def test_the_window_of_the_owner_does_not_wait(self):
        self.free(3)
        self.assertEqual(self.script('play_match.sh')[0], 0)
        self.assertEqual(self.script('play_battle.sh', '50')[0], 0)


if __name__ == '__main__':
    unittest.main()
