#!/usr/bin/env bash
# Blocks of the three levels and their joined pictures: levels.sh <dwarf.glb> <out_dir>
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); mkdir -p "$2"
for n in 1 2 3; do blender -b --factory-startup --python-exit-code 1 -P "$here/levels.py" -- "$1" "$2" $n > "$2/log-$n.txt" 2>&1 & done; wait
cd "$2"
for n in 1 2 3; do magick level-$n-front.png level-$n-corner.png level-$n-rear.png -background white -alpha remove -alpha off +append level-$n-sheet.png; done
magick level-?-game.png -gravity south -background white +append levels-game.png
