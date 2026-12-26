#!/usr/bin/env bash
# Draw one option with Codex: make_option.sh <a|b|c> <empty work folder> <folder with the pictures of make_original.py>
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../../../.." && pwd); x=$1 work=$2
art=$root/content/art/dwarves
mkdir -p "$work"
cp "$3/original.png" "$3/original-game.png" "$here/scale/guide-sheet.png" "$here/scale/guide-game.png" "$work/"
cp "$art/dwarf-infantry/concept/character/v005/in-game.png" "$work/infantry.png"
# The two approved siege machines of the same base: the middle view of each sheet.
magick "$art"/{ballista,asba}/concept/character/v001/sheet.png -resize 2400x -gravity center -crop 34%x100%+0+0 +repage -background white +append "$work/family.png"
python3 - "$here/option-prompt.txt" "$here/option-$x.txt" > "$work/prompt.txt" <<'P'
import re, sys
shared, option = (open(p).read() for p in sys.argv[1:])
part = re.fullmatch(r"FAMILY: (.*?)\nPARTS:\n(.*?)\nOPTION:\n(.*?)\n*", option, re.S).groups()
for key, text in zip(("@FAMILY@", "@PARTS@", "@OPTION@"), part):
    shared = shared.replace(key, text)
print(shared)
P
cd "$work"
codex exec --skip-git-repo-check -s workspace-write -C "$work" -i original.png -i original-game.png -i guide-sheet.png -i guide-game.png -i infantry.png -i family.png - < prompt.txt > log.txt 2>&1
