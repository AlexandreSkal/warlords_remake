#!/usr/bin/env bash
# Draw one option with Codex: make_option.sh <a|b|c> <empty work folder> <folder with the picture of make_original.py>
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../../../.." && pwd); x=$1 work=$2
art=$root/content/art/dwarves guide=guide; [ "$x" = c ] && guide=modern
mkdir -p "$work"
cp "$3/original.png" "$work/"
cp "$here/scale/$guide-sheet.png" "$work/guide-sheet.png"; cp "$here/scale/$guide-game.png" "$work/guide-game.png"
magick "$art"/{workshop,armory,foundry,tower-dwarf}/concept/character/v001/in-game.png -gravity center -resize 1536x864^ -crop 900x800+0+0 +repage miff:- | montage - -tile 2x2 -geometry +6+6 "$work/family.png"
cp "$art/dwarf-infantry/concept/character/v005/in-game.png" "$work/infantry.png"
python3 - "$here/option-prompt.txt" "$here/option-$x.txt" > "$work/prompt.txt" <<'PY'
import re, sys
shared, option = (open(p).read() for p in sys.argv[1:])
parts, last = re.fullmatch(r"PARTS:\n(.*?)\nOPTION:\n(.*?)\n*", option, re.S).groups()
print(shared.replace("@PARTS@", parts).replace("@OPTION@", last))
PY
cd "$work"
codex exec --skip-git-repo-check -s workspace-write -C "$work" -i original.png -i guide-sheet.png -i guide-game.png -i family.png -i infantry.png - < prompt.txt > log.txt 2>&1
