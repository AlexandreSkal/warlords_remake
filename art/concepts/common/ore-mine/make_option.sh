#!/usr/bin/env bash
# Draw one option with Codex: make_option.sh <a|b|c> <empty work folder> <output folder of make_original.py>
# B and C also see the Gold Mine the owner chose (VC01): the four mines are one family.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../../../.." && pwd); x=$1 work=$2
mkdir -p "$work"
cp "$3/original.png" "$3/original-game.png" "$here/scale/guide-sheet.png" "$here/scale/guide-game.png" "$work/"
cp "$root/content/art/dwarves/dwarf-infantry/concept/character/v005/in-game.png" "$work/infantry.png"
images=(-i original.png -i original-game.png -i guide-sheet.png -i guide-game.png -i infantry.png) family=
if [[ $x != a ]]; then
  cp "$root/content/art/common/gold-mine/concept/option-c/v001/sheet.png" "$work/gold-mine.png"
  images+=(-i gold-mine.png)
  family="Image 6 (gold-mine.png): the approved Gold Mine of our game, the sister of this building: only its materials, wear, realism, blue and the make of its cart. Never its shape: no drums, no timber tower, no gold, no heap."
fi
python3 - "$here/option-prompt.txt" "$here/option-$x.txt" "$family" > "$work/prompt.txt" <<'P'
import re, sys
shared, option = (open(p).read() for p in sys.argv[1:3])
part = re.fullmatch(r"PARTS:\n(.*?)\nOPTION:\n(.*?)\n*", option, re.S).groups()
for key, text in zip(("@PARTS@", "@OPTION@", "@FAMILY@"), (*part, sys.argv[3])):
    shared = shared.replace(key, text)
print(shared)
P
cd "$work"
codex exec --skip-git-repo-check -s workspace-write -C "$work" "${images[@]}" - < prompt.txt > log.txt 2>&1
