#!/usr/bin/env bash
# Draw one option with Codex: make_option.sh <a|b|c> <empty work folder> <folder with the pictures of make_original.py>
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../../../.." && pwd); x=$1 work=$2
art=$root/content/art
mkdir -p "$work"
cp "$3/original.png" "$3/original-game.png" "$3/original-body.png" "$work/"
cp "$art/dwarves/aafb/concept/character/v001/sheet.png" "$work/sister-sheet.png"
cp "$art/dwarves/aafb/concept/character/v001/in-game.png" "$work/sister-game.png"
cp "$art/orcs/orc/concept/character/v001/in-game.png" "$work/orc-game.png"
images=(-i original.png -i original-game.png -i original-body.png -i sister-sheet.png -i sister-game.png -i orc-game.png)
if [ "$x" != a ]; then
  cp "$art/orcs/kobold/concept/character/v001/character-front.png" "$work/kobold.png"
  images+=(-i kobold.png)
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
