#!/usr/bin/env python3
"""Clean up after a finished task: its worktree, its local branch and its scratch folder (T660).

    agents/finish-task.py T660                    clean this task
    agents/finish-task.py T660 --check            only say what would go, delete nothing
    agents/finish-task.py --done [--check]        every worktree whose task is done
    agents/finish-task.py T660 --review           also a task in `review`: folder and scratch go, the branch stays (T661)
    agents/finish-task.py T660 --scratch-checked  also a scratch folder with models that are not in warlords-media

Run it from the primary checkout. It deletes only when the task is `done` on main, everything is committed, merged and pushed,
no process works in the folder, and no ignored file (Content/, SourceArt/...) exists there alone. Otherwise it says why and
deletes nothing. It never forces git. Ends with 0 when clean, 1 when something stayed, 2 on wrong use.
"""
import argparse
import hashlib
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

# Folders that any build, test or run makes again. Everything else that git ignores must also be in the primary checkout.
REBUILT = {'__pycache__', 'node_modules', 'Binaries', 'Intermediate', 'DerivedDataCache', 'Saved', 'test-results', 'playwright-report',
           'logs', 'cache'}
OWNERS = {'TestLayouts.json'}                     # saved by the owner in the game, inside Saved/
MODELS = {'.blend', '.glb', '.fbx'}


def git(*args, at, check=True):
    return subprocess.run(['git', *args], cwd=at, check=check, capture_output=True, text=True)


def primary_checkout():
    common = git('rev-parse', '--path-format=absolute', '--git-common-dir', at=Path.cwd()).stdout.strip()
    return Path(common).parent


def tasks_on_main(repo):
    """{number: (status, branch)} as committed on main."""
    out = git('grep', '-E', '^(status|branch):', 'main', '--', 'tasks/', at=repo, check=False).stdout
    tasks = {}
    for line in out.splitlines():
        hit = re.match(r'main:tasks/(T\d+)[^:]*:(status|branch):\s*([^\s#]*)', line)
        if hit:
            tasks.setdefault(hit[1], {}).setdefault(hit[2], hit[3])     # the first is the front matter
    return tasks


def worktrees(repo):
    """{number: (folder, branch)} of the worktrees of tasks, never the primary checkout."""
    found = {}
    for block in git('worktree', 'list', '--porcelain', at=repo).stdout.split('\n\n'):
        fields = dict(line.partition(' ')[::2] for line in block.splitlines())
        branch = fields.get('branch', '').removeprefix('refs/heads/')
        hit = re.match(r'(?:claude|codex)/(T\d+)-', branch)
        folder = Path(fields.get('worktree', repo))
        if hit and folder != repo and folder.is_dir():
            found[hit[1]] = (folder, branch)
    return found


def processes_in(folder):
    inside = lambda path: path == str(folder) or path.startswith(f'{folder}/')
    for proc in Path('/proc').glob('[0-9]*'):
        try:
            words = (proc / 'cmdline').read_bytes().decode(errors='replace').split('\0')
            if inside(os.readlink(proc / 'cwd')) or any(map(inside, words)):
                yield f'{proc.name} {Path(words[0]).name}'
        except OSError:
            continue                              # ended meanwhile, or of another user


def only_there(folder, repo):
    listed = git('ls-files', '-z', '--others', '--ignored', '--exclude-standard', at=folder).stdout.split('\0')
    for name in filter(None, listed):
        path = Path(name)
        rebuilt = REBUILT & set(path.parts) and path.name not in OWNERS
        if not rebuilt and not (folder / path).is_symlink() and not (repo / path).exists():
            yield name


def some(names):
    names = list(names)
    return ', '.join(names[:5]) + (f' and {len(names) - 5} more' if len(names) > 5 else '')


def reasons_to_keep(number, folder, branch, tasks, repo):
    for other, task in sorted(tasks.items()):
        if other != number and task.get('branch') == branch and task.get('status') not in ('done', 'retired'):
            yield f'{other} uses the same branch and is "{task.get("status")}"'
    if git('status', '--porcelain', at=folder).stdout.strip():
        yield 'it has files not committed'
    if git('merge-base', '--is-ancestor', branch, 'main', at=repo, check=False).returncode:
        yield f'{branch} has commits that are not in main'
    elif git('merge-base', '--is-ancestor', branch, 'refs/remotes/origin/main', at=repo, check=False).returncode:
        yield 'main is not pushed to origin'
    if busy := list(processes_in(folder)):
        yield f'the folder is in use by {some(busy)}'
    if alone := list(only_there(folder, repo)):
        yield f'files that exist only there: {some(alone)}; bring them to the primary checkout or to warlords-media, or delete them'


def digest(path):
    with open(path, 'rb') as file:
        return hashlib.file_digest(file, 'sha256').hexdigest()


def models_not_in_media(scratch, media):
    models = [p for p in scratch.rglob('*') if p.suffix.lower() in MODELS and p.is_file()]
    if not models:
        return []
    by_size = {}
    for path in media.rglob('*'):
        if path.suffix.lower() in MODELS and path.is_file():
            by_size.setdefault(path.stat().st_size, []).append(path)
    return [str(m.relative_to(scratch)) for m in models
            if not any(digest(m) == digest(other) for other in by_size.get(m.stat().st_size, []))]


def finish(number, repo, tasks, trees, check, scratch_checked, review):
    """Clean one task. True when nothing of it stayed."""
    say = lambda text: print(f'{number}: {text}')
    status = tasks.get(number, {}).get('status')
    keep_branch = review and status == 'review'
    if status not in ('done', 'retired') and not keep_branch:
        say(f'kept, its status on main is "{status}", not "done"')
        return False
    if number in trees:
        folder, branch = trees[number]
        if why := list(reasons_to_keep(number, folder, branch, {} if keep_branch else tasks, repo)):
            say('kept, ' + '; '.join(why))
            return False
        if check:
            say(f'would remove {folder}' + ('' if keep_branch else f' and the branch {branch}'))
        else:
            for command in [['worktree', 'remove', str(folder)], ['branch', '-d', branch]][:1 if keep_branch else 2]:
                done = git(*command, at=repo, check=False)
                if done.returncode:
                    say(f'git {command[0]} refused: {done.stderr.strip()}')
                    return False
            say(f'removed {folder}' + ('' if keep_branch else f' and the branch {branch}'))
    scratch = Path.home() / f'.cache/warlords-{number}'
    if scratch.is_dir() and not scratch.is_symlink():
        if busy := list(processes_in(scratch)):
            say(f'scratch kept, {scratch} is in use by {some(busy)}')
            return False
        if not scratch_checked and (models := models_not_in_media(scratch, repo.parent / 'warlords-media')):
            say(f'scratch kept, {scratch} has models that are not in warlords-media: {some(models)}; '
                'copy what is worth keeping, then use --scratch-checked')
            return False
        if check:
            say(f'would remove {scratch}')
        else:
            shutil.rmtree(scratch)
            say(f'removed {scratch}')
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('number', nargs='?')
    parser.add_argument('--done', action='store_true')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--review', action='store_true')
    parser.add_argument('--scratch-checked', action='store_true')
    args = parser.parse_args()
    if bool(args.number) == args.done or (args.done and (args.scratch_checked or args.review)):
        parser.error('give one task number, or --done alone')
    if args.number and not re.fullmatch(r'T\d{3,5}', args.number):
        parser.error(f'a task number is like T660, not {args.number!r}')
    repo = primary_checkout()
    tasks, trees = tasks_on_main(repo), worktrees(repo)
    numbers = [args.number] if args.number else sorted(n for n in trees if tasks.get(n, {}).get('status') in ('done', 'retired'))
    results = [finish(n, repo, tasks, trees, args.check, args.scratch_checked, args.review) for n in numbers]
    return 0 if all(results) else 1


if __name__ == '__main__':
    sys.exit(main())
