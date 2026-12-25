#!/usr/bin/env bash
# Draw one option with Codex: make_option.sh <a|b|c> <empty work folder> <output folder of make_original.py>
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../../../.." && pwd); x=$1 work=$2
mkdir -p "$work"
cp "$3/original.png" "$3/original-game.png" "$here/scale/guide-sheet.png" "$here/scale/guide-game.png" "$work/"
cp "$root/content/art/dwarves/dwarf-infantry/concept/character/v005/in-game.png" "$work/infantry.png"
family=()
if [ "$x" != a ]; then  # the Gold Mine the owner chose, for the make of the cart and the barrels
  cp "$root/content/art/common/gold-mine/concept/option-c/v001/sheet.png" "$work/gold-mine.png"; family=(-i gold-mine.png)
fi
python3 - "$here/option-prompt.txt" "$here/option-$x.txt" > "$work/prompt.txt" <<'P'
import re, sys
shared, option = (open(p).read() for p in sys.argv[1:])
part = re.fullmatch(r"PARTS:\n(.*?)\nOPTION:\n(.*?)\n*", option, re.S).groups()
for key, text in zip(("@PARTS@", "@OPTION@"), part):
    shared = shared.replace(key, text)
family = "" if sys.argv[2].endswith("option-a.txt") else """Image 6 (gold-mine.png): the approved GOLD MINE, of the same family of mines. Take from it only the make of the cart and of the barrels and the finish of wood and iron. Never its tower, drums, heap or gold.
"""
print(shared.replace("@FAMILY@\n", family + "\n"))
P
cd "$work"
codex exec --skip-git-repo-check -s workspace-write -C "$work" -i original.png -i original-game.png -i guide-sheet.png -i guide-game.png -i infantry.png "${family[@]}" - < prompt.txt > log.txt 2>&1
