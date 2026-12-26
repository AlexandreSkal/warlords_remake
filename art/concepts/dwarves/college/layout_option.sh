#!/usr/bin/env bash
# Draw the game picture with the right sizes: layout_option.sh <sheet.png> <empty work folder>
# The middle view of the sheet is laid over the empty scale guide, as large as its blocks, and Codex paints that collage.
# DRY=1 stops after the collage.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../../../.." && pwd); work=$2
mkdir -p "$work"; cp "$1" "$work/sheet.png"
cp "$root/content/art/dwarves/dwarf-infantry/concept/character/v005/in-game.png" "$work/infantry.png"
cd "$work"
magick sheet.png -gravity center -crop 34%x100%+0+0 +repage -bordercolor white -border 4 -fuzz 6% -fill none -draw 'color 0,0 floodfill' -trim +repage tower.png
python3 - "$here/scale/guide-empty.png" <<'PY'
import sys
from PIL import Image
TOP, FOOT, AXIS = 17, 760, 768  # of the blocks in guide-game.png: top of the dome, foot of the posts, middle of the tower
page, tower = Image.open(sys.argv[1]).convert("RGB"), Image.open("tower.png").convert("RGBA")
tower = tower.resize((round(tower.width * (FOOT - TOP) / tower.height), FOOT - TOP), Image.LANCZOS)
left, _, right, _ = tower.crop((0, 0, tower.width, 90)).getchannel("A").point(lambda v: 255 * (v > 128)).getbbox()
page.paste(tower, (AXIS - (left + right) // 2, TOP), tower)
page.save("layout.png")
PY
[ -n "${DRY:-}" ] && exit
codex exec --skip-git-repo-check -s workspace-write -C "$work" -i layout.png -i sheet.png -i infantry.png - < "$here/layout-prompt.txt" > log.txt 2>&1
