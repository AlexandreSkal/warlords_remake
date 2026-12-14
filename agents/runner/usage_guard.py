"""Stop agent work when Codex or Claude usage reaches a limit.

    python usage_guard.py status
    python usage_guard.py run -- codex exec ...

Reads Codex usage from its session logs and Claude usage from
`claude -p /usage`. Neither spends tokens nor opens credential files.
Exit code 75 means stopped at the limit, or usage could not be read.
"""
import argparse
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

STOPPED = 75
RECENT_LOGS = 30
MAX_UNKNOWN = 3


class UsageUnknown(Exception):
    pass


def parse_claude(text):
    found = re.findall(r'^Current ([^:\n]+): (\d+(?:\.\d+)?)% used', text, re.M)
    if not found:
        raise UsageUnknown('claude: no percentage in /usage')
    return {name: float(percent) for name, percent in found}


def read_claude():
    command = shutil.which('claude')
    if not command:
        raise UsageUnknown('claude: command not found')
    try:
        result = subprocess.run([command, '-p', '/usage'], stdin=subprocess.DEVNULL, capture_output=True,
                                encoding='utf-8', errors='replace', timeout=90)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise UsageUnknown('claude: /usage failed') from error
    return parse_claude(result.stdout)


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
                if limits and limits.get('primary') and stamp > newest[0]:
                    newest = (stamp, limits)
    if not newest[1]:
        raise UsageUnknown('codex: no usage reading in the session logs')
    usage = {}
    for key, name in (('primary', '5h'), ('secondary', 'week')):
        window = newest[1].get(key)
        if window:
            usage[name] = 0.0 if window['resets_at'] <= now else window['used_percent']
    return usage


def read_all():
    return {'codex': read_codex(), 'claude': read_claude()}


def describe(usage):
    return ', '.join(f'{agent} {name} {percent:g}%'
                     for agent, windows in usage.items() for name, percent in windows.items())


def reached(usage, limit):
    over = {agent: {name: percent for name, percent in windows.items() if percent >= limit}
            for agent, windows in usage.items()}
    return describe(over) or None


def log(message):
    print(f'[usage-guard {time.strftime("%H:%M")}] {message}', file=sys.stderr, flush=True)


def stop_tree(process):
    if os.name == 'nt':
        subprocess.run(['taskkill', '/T', '/F', '/PID', str(process.pid)], capture_output=True)
    else:
        os.killpg(process.pid, signal.SIGKILL)
    process.wait()


def run(command, limit, interval, read=read_all):
    try:
        usage = read()
    except UsageUnknown as error:
        log(f'not started, usage unknown: {error}')
        return STOPPED
    over = reached(usage, limit)
    if over:
        log(f'not started, limit {limit:g}%: {over}')
        return STOPPED
    log(f'start: {describe(usage)}')
    process = subprocess.Popen([shutil.which(command[0]) or command[0], *command[1:]],
                               start_new_session=os.name != 'nt')
    unknown = 0
    try:
        while True:
            try:
                return process.wait(timeout=interval)
            except subprocess.TimeoutExpired:
                pass
            try:
                over = reached(read(), limit)
                unknown = 0
            except UsageUnknown as error:
                unknown += 1
                over = str(error) if unknown >= MAX_UNKNOWN else None
            if over:
                log(f'stopped, limit {limit:g}%: {over}')
                return STOPPED
    finally:
        if process.poll() is None:
            stop_tree(process)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('action', choices=['status', 'run'])
    parser.add_argument('--limit', type=float, default=60)
    parser.add_argument('--interval', type=float, default=60, help='seconds between checks')
    parser.add_argument('command', nargs='*')
    args = parser.parse_args()
    if args.action == 'run':
        if not args.command:
            parser.error('run needs a command after --')
        return run(args.command, args.limit, args.interval)
    try:
        usage = read_all()
    except UsageUnknown as error:
        print(f'unknown: {error}')
        return STOPPED
    over = reached(usage, args.limit)
    print(describe(usage))
    print(f'STOP at {args.limit:g}%: {over}' if over else f'OK, below {args.limit:g}%')
    return STOPPED if over else 0


if __name__ == '__main__':
    sys.exit(main())
