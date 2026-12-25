#!/usr/bin/env bash
# Draw a larger level from the approved concept with Codex (T375):
# draw_level.sh <2|3> <empty work folder> <output folder of make_original.py>
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../../../.." && pwd); n=$1 work=$2
mkdir -p "$work"
approved="$root/content/art/common/gold-mine/concept/character/v001"
cp "$approved/sheet.png" "$work/approved-sheet.png"; cp "$approved/in-game.png" "$work/approved-in-game.png"
cp "$here/scale/level-$n-sheet.png" "$work/guide-sheet.png"; cp "$here/scale/level-$n-game.png" "$work/guide-game.png"
cp "$3/level-$n-game.png" "$work/original.png"
cp "$root/content/art/dwarves/dwarf-infantry/concept/character/v005/in-game.png" "$work/infantry.png"
python3 - "$here/level-prompt.txt" "$here/level-$n.txt" "$n" > "$work/prompt.txt" <<'P'
import re, sys
shared, level = (open(p).read() for p in sys.argv[1:3])
shape, parts, scale = re.fullmatch(r"SHAPE: (.*?)\nPARTS:\n(.*?)\nSCALE:\n(.*?)\n*", level, re.S).groups()
for key, text in (("@SHAPE@", shape), ("@PARTS@", parts), ("@SCALE@", scale), ("@N@", sys.argv[3])):
    shared = shared.replace(key, text)
print(shared)
P
cd "$work"
codex exec --skip-git-repo-check -s workspace-write -C "$work" -i approved-sheet.png -i approved-in-game.png -i guide-sheet.png -i guide-game.png -i original.png -i infantry.png - < prompt.txt > log.txt 2>&1
