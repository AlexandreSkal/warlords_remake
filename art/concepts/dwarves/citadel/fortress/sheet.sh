#!/bin/sh
# Renders the five levels and joins them in one labelled sheet.
#   sheet.sh <dwarf.glb> <out_dir>
set -e
here=$(dirname "$0")
export here dwarf="$1" out="$2"
# Three at a time: Blender takes several cores for each.
printf '%s\n' 1 2 3 4 5 | xargs -P 3 -I{} sh -ec '
  blender -b --factory-startup --python-exit-code 1 -P "$here/levels.py" -- "$dwarf" "$out" {} >"$out/level-{}.log" 2>&1
  magick "$out/level-{}.png" -quality 88 "$out/level-{}.jpg"'
# The font is named by file: the default one has no letters on this machine.
montage -font /usr/share/fonts/TTF/DejaVuSans.ttf -pointsize 40 -fill white -background '#222' \
  -label 'Nível 1' "$2/level-1.png" -label 'Nível 2' "$2/level-2.png" -label 'Nível 3' "$2/level-3.png" \
  -label 'Nível 4' "$2/level-4.png" -label 'Nível 5' "$2/level-5.png" \
  -tile 2x -geometry 1100x+8+8 -depth 8 "$2/levels-sheet.png"
