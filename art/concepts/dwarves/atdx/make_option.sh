#!/usr/bin/env bash
# Draw one option with Codex: make_option.sh <a|b|c> <empty work folder> <folder with the pictures of make_original.py>
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../../../.." && pwd); x=$1 work=$2
art=$root/content/art/dwarves
mkdir -p "$work"
cp "$3"/original{,-front,-back,-king}.png "$here"/scale/guide-{sheet,game}.png "$work/"
cp "$art/asca/concept/character/v001/in-game.png" "$work/catapult-game.png"
images=(-i original.png -i original-front.png -i original-back.png -i original-king.png -i guide-sheet.png -i guide-game.png -i catapult-game.png)
if [ "$x" != a ]; then
  cp "$art/dwarf-lord/concept/character/v002/character-front.png" "$work/lord.png"
  images+=(-i lord.png)
fi
python3 - "$here/option-prompt.txt" "$here/option-$x.txt" > "$work/prompt.txt" <<'P'
import re, sys
shared, option = (open(p).read() for p in sys.argv[1:])
parts = re.fullmatch(r"STYLE: (.*?)\nPARTS:\n(.*?)\nOPTION: (.*?)\n*", option, re.S).groups()
for key, text in zip(("@STYLE@", "@PARTS@", "@OPTION@"), parts):
    shared = shared.replace(key, text)
print(shared)
P
cd "$work"
codex exec --skip-git-repo-check -s workspace-write -C "$work" "${images[@]}" - < prompt.txt > log.txt 2>&1
