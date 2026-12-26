#!/usr/bin/env bash
# Correct single parts of a drawn sheet with Codex: fix_option.sh <b|c> <work folder of the last round> <empty folder> [fix2]
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); x=$1 from=$2 work=$3 round=${4:-fix}
mkdir -p "$work"
cp "$from/original.png" "$from/guide-sheet.png" "$work/"; cp "$from/sheet.png" "$work/first.png"
python3 -c 'import sys; a, b = (open(p).read() for p in sys.argv[1:]); print(a.replace("@FIX@", b.strip()))' "$here/fix-prompt.txt" "$here/option-$x-$round.txt" > "$work/prompt.txt"
cd "$work"
codex exec --skip-git-repo-check -s workspace-write -C "$work" -i first.png -i original.png -i guide-sheet.png - < prompt.txt > log.txt 2>&1
