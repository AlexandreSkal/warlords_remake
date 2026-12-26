#!/usr/bin/env bash
# Draw the game picture again with the right sizes: layout_option.sh <a|b|c> <sheet.png> <empty work folder>
# The middle view of the sheet is laid over the scale guide, as large as its blocks, and Codex paints that collage.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../../../.." && pwd); x=$1 work=$3
guide=guide; [ "$x" = c ] && guide=modern
mkdir -p "$work"; cp "$2" "$work/sheet.png"
cp "$root/content/art/dwarves/dwarf-infantry/concept/character/v005/in-game.png" "$work/infantry.png"
cd "$work"
# The machine of the blocks spans x 640 to 878 and ends at y 500 in the guide (1536 x 864).
magick sheet.png -gravity center -crop 34%x100%+0+0 +repage -bordercolor white -border 4 -fuzz 6% -fill none -draw 'color 0,0 floodfill' -trim +repage -resize 238x machine.png
high=$(identify -format %h machine.png)
# The blocks and their shadow are painted over with the colour of the ground first.
magick "$here/scale/$guide-game.png" -fill '#686f51' -draw 'polygon 640,225 960,225 960,400 860,450 745,522 640,470' machine.png -geometry "+641+$((512 - high))" -composite layout.png
[ -n "${DRY:-}" ] && exit
codex exec --skip-git-repo-check -s workspace-write -C "$work" -i layout.png -i sheet.png -i infantry.png - < "$here/layout-prompt.txt" > log.txt 2>&1
