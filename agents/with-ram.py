#!/usr/bin/env python3
"""Run heavy work on pc-gamer only when its estimated memory is free (T652).

    agents/with-ram.py <job or GB> [--wait MINUTES] -- <command ...>
    agents/with-ram.py <job or GB> --check      only says whether there is room now (exit 0 or 75)

Room: what Linux calls available, less what others started this way reserved and do not use yet, less a margin.
Without room it looks again every 15 seconds for 20 minutes (--wait), then ends with 75 and runs nothing: try again in
20 minutes. Otherwise the exit code is that of the command. The peak of each run goes to peaks.tsv in the state folder,
to correct the estimates below.
"""
import argparse
import fcntl
import math
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

GB = 1 << 20  # in kB, as /proc counts
MARGIN = 2.0  # GB that stay free for the desktop and the agents
NO_ROOM = 75
# GB of each job. Correct them with peaks.tsv; where a number comes from is said beside it.
JOBS = {
    'blender': 4,        # a guess: one light model or its clips
    'blender-solid': 2,  # work, show, film, export and ruin of the building solids: 1.5 at most in 255 runs of peaks.tsv (T690)
    'blender-heavy': 10,  # a guess: high detail meshes, bakes
    'match': 4,          # play_matches.sh, one match without graphics
    'unreal': 8,         # a guess: editor or match with graphics, imports
    'unreal-tests': 12,  # C++ build and tests; EyrieUpgrade needs over 8 and passes with 12 (T497)
    'unreal-citadel': 22,  # Hud.Screen.Upgrade takes over 20 (T444)
}
MEMINFO = Path(os.environ.get('WARLORDS_RAM_MEMINFO', '/proc/meminfo'))
STATE = Path(os.environ.get('WARLORDS_RAM_DIR') or Path.home() / '.cache/warlords-ram')


def say(text):
    print(f'with-ram: {text}', file=sys.stderr, flush=True)


def memory():
    lines = dict(line.split(':', 1) for line in MEMINFO.read_text().splitlines())
    return tuple(int(lines[key].split()[0]) for key in ('MemTotal', 'MemAvailable'))


def processes():
    """pid -> (parent, start time, resident kB)"""
    found, page = {}, os.sysconf('SC_PAGE_SIZE') // 1024
    for folder in Path('/proc').iterdir():
        if folder.name.isdigit():
            try:
                fields = (folder / 'stat').read_text().rsplit(')', 1)[1].split()
            except OSError:
                continue  # it ended meanwhile
            found[int(folder.name)] = (int(fields[1]), fields[19], int(fields[21]) * page)
    return found


def used_by(pid, table):
    """Resident kB of a process and all below it."""
    below = {}
    for each, (parent, _, _) in table.items():
        below.setdefault(parent, []).append(each)
    total, todo = 0, [pid]
    while todo:
        each = todo.pop()
        total += table[each][2] if each in table else 0
        todo += below.get(each, [])
    return total


def reserve(need):
    """Take the memory if there is room, under a lock. Returns (room in kB, reservation file or None)."""
    STATE.mkdir(parents=True, exist_ok=True)
    with open(STATE / 'lock', 'w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        table, promised = processes(), 0
        for file in STATE.glob('*.job'):
            pid, (start, kb) = int(file.stem), file.read_text().split()
            if pid in table and table[pid][1] == start:
                promised += max(0, int(kb) - used_by(pid, table))
            else:
                file.unlink()
        room = memory()[1] - promised - int(MARGIN * GB)
        if room < need:
            return room, None
        mine = STATE / f'{os.getpid()}.job'
        mine.write_text(f'{table[os.getpid()][1]} {need}')
        return room, mine


def run(command):
    """Returns (exit code, peak in kB)."""
    child, stopped = None, []

    def stop(number, _):
        stopped.append(number)
        if child:
            child.send_signal(number)

    for number in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):
        signal.signal(number, stop)
    try:
        child = subprocess.Popen(command, env={**os.environ, 'WARLORDS_RAM_HELD': '1'})
    except OSError as error:
        say(error)
        return 127, 0
    if stopped:
        child.send_signal(stopped[0])
    peak = 0
    while True:
        peak = max(peak, used_by(child.pid, processes()))
        try:
            code = child.wait(1)
            return (128 - code if code < 0 else code), peak
        except subprocess.TimeoutExpired:
            pass


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('job', help='GB, or one of: ' + ', '.join(f'{k} ({v})' for k, v in JOBS.items()))
    parser.add_argument('--wait', type=float, default=os.environ.get('WARLORDS_RAM_WAIT', '20'), help='minutes (20, or WARLORDS_RAM_WAIT)')
    parser.add_argument('--every', type=float, default=15, help='seconds between two looks (15)')
    parser.add_argument('--check', action='store_true')
    own, command = sys.argv[1:], []
    if '--' in own:
        cut = own.index('--')
        own, command = own[:cut], own[cut + 1:]
    options = parser.parse_args(own)
    try:
        gb = float(JOBS.get(options.job, options.job))
    except ValueError:
        parser.error(f"no job '{options.job}'; give GB or one of {', '.join(JOBS)}")
    if not (math.isfinite(gb) and gb > 0):
        parser.error('the memory must be a number above 0')
    if bool(command) == options.check:
        parser.error('give either --check or -- and a command')
    if command and os.environ.get('WARLORDS_RAM_HELD'):  # the one around it holds the memory already
        try:
            os.execvp(command[0], command)
        except OSError as error:
            say(error)
            return 127
    need = int(gb * GB)
    if need + MARGIN * GB > memory()[0]:
        say(f'{gb:g} GB and the margin of {MARGIN:g} are more than this machine has')
        return 2

    until, told = time.monotonic() + options.wait * 60, False
    while True:
        room, mine = reserve(need)
        if options.check:
            if mine:
                mine.unlink()
            say(f"{'room' if mine else 'NO room'} for {gb:g} GB: {room / GB:.1f} GB can be taken")
            return 0 if mine else NO_ROOM
        if mine:
            break
        left = until - time.monotonic()
        if left <= 0:
            say(f'NOT RUN: it needs {gb:g} GB and {room / GB:.1f} can be taken. Try again in 20 minutes.')
            return NO_ROOM
        if not told:
            say(f'waiting up to {options.wait:g} minutes: it needs {gb:g} GB and {room / GB:.1f} can be taken')
            told = True
        time.sleep(min(options.every, left))
    try:
        code, peak = run(command)
    finally:
        mine.unlink(missing_ok=True)
    say(f'peak {peak / GB:.1f} GB, estimate {gb:g}' + (': raise the estimate' if peak > need else ''))
    with open(STATE / 'peaks.tsv', 'a') as peaks:
        peaks.write(f"{time.strftime('%F %T')}\t{options.job}\t{gb:g}\t{peak / GB:.1f}\t{code}\t{' '.join(command)[:200]!r}\n")
    return code


if __name__ == '__main__':
    sys.exit(main())
