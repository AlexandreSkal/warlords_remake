#!/usr/bin/env bash
# Correct a drawn option: fix_option.sh <a|b|c> <work folder of make_option.sh> <empty work folder>
# First the sheet is edited (option-<x>-fix.txt). Then its middle view is laid over the scale guide, as large
# as its blocks, and Codex paints that collage, so that the machine keeps its size against the dwarves.
# With a sheet.png already in the work folder only the game picture is drawn (option B: patch_option_b.py).
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); x=$1 from=$2 work=$3
mkdir -p "$work"
cp "$from/original.png" "$from/original-game.png" "$from/infantry.png" "$work/"; cp "$from/sheet.png" "$work/old-sheet.png"
python3 -c 'import sys; a, b = (open(p).read() for p in sys.argv[1:]); print(a.replace("@FIX@", b.strip()))' "$here/fix-prompt.txt" "$here/option-$x-fix.txt" > "$work/fix.txt"
cd "$work"
[ -f sheet.png ] || codex exec --skip-git-repo-check -s workspace-write -C "$work" -i old-sheet.png -i original.png -i original-game.png - < fix.txt > log-sheet.txt 2>&1
# The machine of the blocks spans x 590 to 943 and ends at y 595 in the guide (1536 x 864).
magick sheet.png -gravity center -crop 34%x100%+0+0 +repage -bordercolor white -border 4 -fuzz 6% -fill none -draw 'color 0,0 floodfill' -fuzz 3% -transparent white -trim +repage -resize 353x machine.png
high=$(identify -format %h machine.png)
# The blocks and their shadow are painted over with the colour of the ground first.
magick "$here/scale/guide-game.png" -fill '#686f51' -draw 'polygon 575,230 1000,230 1000,450 850,615 575,615' machine.png -geometry "+590+$((595 - high))" -composite layout.png
codex exec --skip-git-repo-check -s workspace-write -C "$work" -i layout.png -i sheet.png -i infantry.png - < "$here/layout-prompt.txt" > log-game.txt 2>&1
