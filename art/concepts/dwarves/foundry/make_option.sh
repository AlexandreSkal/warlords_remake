#!/usr/bin/env bash
# Draw one option with Codex: make_option.sh <a|b|c> <empty work folder> <folder with original.png of make_original.py>
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../../../.." && pwd); x=$1 work=$2
art=$root/content/art/dwarves
mkdir -p "$work"
cp "$3/original.png" "$here/scale/guide-sheet.png" "$here/scale/guide-game.png" "$work/"
cp "$art/armory/concept/character/v001/sheet.png" "$work/approved.png"
cp "$art/dwarven-smith/concept/character/v003/in-game.png" "$work/smith.png"
python3 - "$here/option-prompt.txt" "$here/option-$x.txt" > "$work/prompt.txt" <<'P'
import re, sys
shared, option = (open(p).read() for p in sys.argv[1:])
part = re.fullmatch(r"PARTS:\n(.*?)\nOPTION:\n(.*?)\n*", option, re.S).groups()
for key, text in zip(("@PARTS@", "@OPTION@"), part):
    shared = shared.replace(key, text)
print(shared)
P
cd "$work"
codex exec --skip-git-repo-check -s workspace-write -C "$work" -i original.png -i guide-sheet.png -i guide-game.png -i approved.png -i smith.png - < prompt.txt > log.txt 2>&1
