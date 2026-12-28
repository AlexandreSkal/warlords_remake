#!/usr/bin/env bash
# Second round (T570): make_manned.sh <d|e> <empty work folder> <folder with own.png, stone.png, palisade.png, logs.png>
# The last three are pictures of another game the owner sent in the chat; they are not in git.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); x=$1 work=$2
mkdir -p "$work"; cp "$3"/{own,stone,palisade,logs}.png "$here"/scale/guide-manned{,-sheet}.png "$work/"
python3 -c 'import sys; a, b = (open(p).read() for p in sys.argv[1:]); print(a.replace("@PARTS@", b.strip()))' "$here/manned-prompt.txt" "$here/manned-$x.txt" > "$work/prompt.txt"
cd "$work"
codex exec --skip-git-repo-check -s workspace-write -C "$work" -i guide-manned.png -i guide-manned-sheet.png -i own.png -i stone.png -i palisade.png -i logs.png - < prompt.txt > log.txt 2>&1
