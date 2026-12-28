#!/usr/bin/env bash
# Draw one option with Codex: make_option.sh <a|b|c> <empty work folder> <original.png of make_original.py>
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../../../.." && pwd); x=$1 work=$2
mkdir -p "$work"
cp "$3" "$work/original.png"; cp "$here/scale/"guide-{game,sheet}.png "$work/"
montage "$root"/content/art/dwarves/{armory,citadel-wbc2,foundry,tower-dwarf}/concept/character/v001/in-game.png -resize 900x506 -tile 2x2 -geometry +6+6 "$work/family.png"
python3 - "$here/option-prompt.txt" "$here/option-$x.txt" > "$work/prompt.txt" <<'PY'
import sys
shared, option = (open(p).read() for p in sys.argv[1:])
parts, last = option.split("\n@\n")
print(shared.replace("@PARTS@", parts).replace("@OPTION@", last.strip()))
PY
cd "$work"
codex exec --skip-git-repo-check -s workspace-write -C "$work" -i original.png -i guide-game.png -i guide-sheet.png -i family.png - < prompt.txt > log.txt 2>&1
