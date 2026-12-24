#!/bin/sh
# Renders the four sides of the five levels on white, as guides for the views.
#   side-guides.sh <dwarf.glb> <out_dir>
set -e
here=$(dirname "$0")
export here dwarf="$1" out="$2"
for n in 1 2 3 4 5; do for side in front left back right; do echo "$n $side"; done; done |
  xargs -P 4 -L 1 sh -ec '
    blender -b --factory-startup --python-exit-code 1 -P "$here/levels.py" -- "$dwarf" "$out" "$0" "$1" >"$out/$0-$1.log" 2>&1
    magick "$out/level-$0-$1.png" -background white -flatten -quality 90 "$out/level-$0-$1.jpg"'
