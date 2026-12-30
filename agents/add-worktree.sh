#!/usr/bin/env bash
# A new worktree that shares its files with the primary checkout, so it takes almost no disk (T661).
#
#   agents/add-worktree.sh <folder> <branch or commit>
#
# The repository has 8 GB of pictures, and `git worktree add` writes them all again. Here the files that are equal are cloned
# (btrfs reflink): two files, one place on the disk until one of them is changed; then only that one gets its own. It is not
# a link: a change in the worktree never reaches the primary checkout. Git then checks each file by its content and writes
# what differs, so on a disk that cannot clone the result is the same, only slower. A branch is checked out, a commit or
# origin/<branch> gives a detached worktree.
set -euo pipefail

[[ $# -eq 2 ]] || { echo 'usage: add-worktree.sh <folder> <branch or commit>' >&2; exit 1; }
folder=$1 ref=$2
primary=$(dirname "$(git rev-parse --path-format=absolute --git-common-dir)")
[[ ! -e $folder ]] || { echo "add-worktree: $folder exists already" >&2; exit 1; }

detach=(--detach)
if git show-ref --verify --quiet "refs/heads/$ref"; then detach=(); fi
git worktree add --quiet --no-checkout "${detach[@]}" "$folder" "$ref" >&2
folder=$(cd "$folder" && pwd -P)

# Tracked files of the primary whose blob is the same in the new worktree and that nobody has open work in.
same=$(mktemp)
trap 'rm -f "$same"' EXIT
python3 - "$primary" "$folder" >"$same" <<'PY'
import subprocess, sys
primary, folder = sys.argv[1:]
def git(at, *args):
    return subprocess.run(['git', *args], cwd=at, check=True, capture_output=True).stdout.split(b'\0')
wanted = {}
for line in filter(None, git(folder, 'ls-tree', '-r', '-z', 'HEAD')):
    about, name = line.split(b'\t', 1)
    mode, _, blob = about.split()
    wanted[name] = mode, blob
touched = set(git(primary, 'diff-files', '--name-only', '-z'))
for line in filter(None, git(primary, 'ls-files', '-s', '-z')):
    about, name = line.split(b'\t', 1)
    mode, blob, stage = about.split()
    if stage == b'0' and mode != b'160000' and name not in touched and wanted.get(name) == (mode, blob):
        sys.stdout.buffer.write(name + b'\0')
PY
if [[ -s $same ]]; then
  (cd "$primary" && xargs -0 cp --archive --parents --reflink=always -t "$folder" -- <"$same" 2>/dev/null) ||
    echo 'add-worktree: this disk cannot share all files, git writes the rest' >&2
fi

# Git reads every clone, compares it with what it must be, and writes only what is missing or different.
git -C "$folder" read-tree HEAD
git -C "$folder" update-index -q --refresh >/dev/null || true
git -C "$folder" checkout --quiet --force
