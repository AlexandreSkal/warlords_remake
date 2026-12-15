"""Stop agent work when Codex or Claude usage reaches a limit.

    python usage_guard.py status
    python usage_guard.py run -- codex exec ...

Reads Codex usage from its session logs and Claude usage from
`claude -p /usage`. Neither spends tokens nor opens credential files.
Exit code 75 means stopped at the limit, or usage could not be read.
"""
import argparse
import datetime
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

STOPPED = 75
RECENT_LOGS = 30
MAX_UNKNOWN = 3


class UsageUnknown(Exception):
    pass


def parse_claude(text):
    found = re.findall(r'^Current ([^:\n]+): (\d+(?:\.\d+)?)% used', text, re.M)
    usage = {name: float(percent) for name, percent in found}
    if 'session' not in usage or not any(name.startswith('week') for name in usage):
        raise UsageUnknown('claude: session or week missing in /usage')
    return usage


def parse_claude_result(text):
    try:
        result = json.loads(text)
        if result['num_turns'] != 0:
            raise UsageUnknown('claude: /usage ran as a prompt')
        return parse_claude(result['result'])
    except (ValueError, KeyError, TypeError) as error:
        raise UsageUnknown('claude: unexpected /usage output') from error


def read_claude():
    command = shutil.which('claude')
    if not command:
        raise UsageUnknown('claude: command not found')
    try:
        # Outside the project, so no project context is loaded.
        result = subprocess.run([command, '-p', '/usage', '--output-format', 'json'], cwd=tempfile.gettempdir(),
                                stdin=subprocess.DEVNULL, capture_output=True,
                                encoding='utf-8', errors='replace', timeout=45)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise UsageUnknown('claude: /usage failed') from error
    return parse_claude_result(result.stdout)


def read_codex(root=None, now=None):
    root = root or Path(os.environ.get('CODEX_HOME') or Path.home() / '.codex') / 'sessions'
    now = time.time() if now is None else now
    logs = sorted(root.rglob('*.jsonl'), key=lambda path: path.stat().st_mtime, reverse=True)
    newest = ('', None)
    for path in logs[:RECENT_LOGS]:
        with path.open(encoding='utf-8', errors='replace') as lines:
            for line in lines:
                if '"rate_limits"' not in line:
                    continue
                try:
                    entry = json.loads(line)
                    limits = entry['payload']['rate_limits']
                    stamp = entry['timestamp']
                except (ValueError, KeyError, TypeError):
                    continue
                if limits and limits.get('limit_id') == 'codex' and stamp > newest[0] \
                        and limits.get('primary') and limits.get('secondary'):
                    newest = (stamp, limits)
    if not newest[1]:
        raise UsageUnknown('codex: no usage reading in the session logs')
    usage = {}
    for key, name in (('primary', '5h'), ('secondary', 'week')):
        window = newest[1][key]
        usage[name] = 0.0 if window['resets_at'] <= now else window['used_percent']
    return usage


AGENTS = ('codex', 'claude')


def read_all(agents=AGENTS):
    readers = {'codex': read_codex, 'claude': read_claude}
    return {agent: readers[agent]() for agent in agents}


def describe(usage):
    return ', '.join(f'{agent} {name} {percent:g}%'
                     for agent, windows in usage.items() for name, percent in windows.items())


def reached(usage, limit):
    over = {agent: {name: percent for name, percent in windows.items() if percent >= limit}
            for agent, windows in usage.items()}
    return describe(over) or None


def next_time(text, now=None):
    match = re.fullmatch(r'(\d{2}):(\d{2})', text)
    if not match or int(match[1]) > 23 or int(match[2]) > 59:
        raise ValueError(f'time must be HH:MM, got {text!r}')
    now = now or datetime.datetime.now()
    at = now.replace(hour=int(match[1]), minute=int(match[2]), second=0, microsecond=0)
    return at if at > now else at + datetime.timedelta(days=1)


def log(message):
    print(f'[usage-guard {time.strftime("%H:%M")}] {message}', file=sys.stderr, flush=True)


def stop_tree(process):
    if os.name == 'nt':
        subprocess.run(['taskkill', '/T', '/F', '/PID', str(process.pid)], capture_output=True)
    else:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    try:
        process.wait(timeout=10)
    except subprocess.TimeoutExpired:
        log(f'could not end process {process.pid}; end it by hand')


def run(command, limit, interval, read=read_all, deadline=None):
    try:
        usage = read()
    except UsageUnknown as error:
        log(f'not started, usage unknown: {error}')
        return STOPPED
    over = reached(usage, limit)
    if over:
        log(f'not started, limit {limit:g}%: {over}')
        return STOPPED
    if deadline is not None and time.time() >= deadline:
        log('not started, past the stop time')
        return STOPPED
    log(f'start: {describe(usage)}')
    process = subprocess.Popen([shutil.which(command[0]) or command[0], *command[1:]],
                               start_new_session=os.name != 'nt')
    unknown = 0
    due = time.monotonic() + interval
    try:
        while True:
            try:
                wait = due - time.monotonic()
                if deadline is not None:
                    wait = min(wait, deadline - time.time())
                return process.wait(timeout=max(0, wait))
            except subprocess.TimeoutExpired:
                pass
            if deadline is not None and time.time() >= deadline:
                log('stopped at the stop time')
                return STOPPED
            due = time.monotonic() + interval
            try:
                over = reached(read(), limit)
                unknown = 0
            except UsageUnknown as error:
                unknown += 1
                over = str(error) if unknown >= MAX_UNKNOWN else None
            if process.poll() is not None:
                return process.returncode
            if over:
                log(f'stopped, limit {limit:g}%: {over}')
                return STOPPED
    finally:
        if process.poll() is None:
            stop_tree(process)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    split = argv.index('--') if '--' in argv else len(argv)
    argv, command = argv[:split], argv[split + 1:]
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('action', choices=['status', 'run'])
    parser.add_argument('--limit', type=float, default=60)
    parser.add_argument('--interval', type=float, default=60, help='seconds between checks')
    parser.add_argument('--stop-at', metavar='HH:MM', help='end the command at this local time')
    parser.add_argument('--agents', default=','.join(AGENTS), help='agents to watch, e.g. codex')
    args = parser.parse_args(argv)
    agents = [agent.strip() for agent in args.agents.split(',') if agent.strip()]
    if not agents or set(agents) - set(AGENTS):
        parser.error('--agents takes codex, claude or both')
    read = lambda: read_all(agents)
    if args.action == 'run':
        if not command:
            parser.error('run needs a command after --')
        deadline = next_time(args.stop_at).timestamp() if args.stop_at else None
        return run(command, args.limit, args.interval, read=read, deadline=deadline)
    try:
        usage = read()
    except UsageUnknown as error:
        print(f'unknown: {error}')
        return STOPPED
    over = reached(usage, args.limit)
    print(describe(usage))
    print(f'STOP at {args.limit:g}%: {over}' if over else f'OK, below {args.limit:g}%')
    return STOPPED if over else 0


if __name__ == '__main__':
    sys.exit(main())
