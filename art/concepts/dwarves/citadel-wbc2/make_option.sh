#!/usr/bin/env bash
# Not used yet: the image quota was gone on 2026-12-25, so solid/ made the pictures (T373).
# Draw one option with Codex: make_option.sh <a|b|c> <empty work folder> <folder with the pictures of make_original.py>
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../../../.." && pwd); x=$1 work=$2
art=$root/content/art/dwarves
mkdir -p "$work"
cp "$3/original.png" "$here/scale/guide-sheet.png" "$here/scale/guide-game.png" "$work/"
cp "$art/armory/concept/character/v001/sheet.png" "$work/armory.png"
cp "$art/dwarf-infantry/concept/character/v005/in-game.png" "$work/infantry.png"
python3 - "$here/option-prompt.txt" "$here/option-$x.txt" > "$work/prompt.txt" <<'P'
import re, sys
shared, option = (open(p).read() for p in sys.argv[1:])
parts, last = re.fullmatch(r"PARTS:\n(.*?)\nOPTION:\n(.*?)\n*", option, re.S).groups()
print(shared.replace("@PARTS@", parts).replace("@OPTION@", last))
P
cd "$work"
codex exec --skip-git-repo-check -s workspace-write -C "$work" -i original.png -i guide-sheet.png -i guide-game.png -i armory.png -i infantry.png - < prompt.txt > log.txt 2>&1
