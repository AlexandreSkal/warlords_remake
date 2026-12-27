#!/usr/bin/env bash
# Draw one option with Codex: make_option.sh <a|b|c> <empty work folder> <folder with the pictures of make_original.py>
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../../../.." && pwd); x=$1 work=$2
art=$root/content/art/dwarves
mkdir -p "$work"
cp "$3/original.png" "$3/original-game.png" "$3/original-body.png" "$here/scale/guide-sheet.png" "$here/scale/guide-game.png" "$work/"
cp "$art/aaeg/concept/character/v001/in-game.png" "$work/eagle-game.png"
images=(-i original.png -i original-game.png -i original-body.png -i guide-sheet.png -i guide-game.png -i eagle-game.png)
if [ "$x" != a ]; then
  cp "$art/dwarf-runner/concept/character/v002/character-front.png" "$work/runner.png"
  images+=(-i runner.png)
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
