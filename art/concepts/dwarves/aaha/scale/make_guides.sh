#!/usr/bin/env bash
# Both guide pictures: make_guides.sh <dwarf.glb> <work folder>
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); w=$2; mkdir -p "$w"
blender -b --factory-startup -P "$here/blockout.py" -- "$1" "$w" > "$w/log.txt" 2>&1
magick montage "$w"/view-{front,side,high-front,high-back}.png -background white -tile 2x2 -geometry +0+0 "$w/guide-sheet.png"
magick "$w/guide-sheet.png" -background white -alpha remove "$here/guide-sheet.png"
cp "$w/guide-game.png" "$here/guide-game.png"
