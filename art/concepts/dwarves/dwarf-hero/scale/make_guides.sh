#!/usr/bin/env bash
# Both guide pictures: make_guides.sh <dwarf.glb> <work folder>
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); w=$2; mkdir -p "$w"
blender -b --factory-startup -P "$here/blockout.py" -- "$1" "$w" > "$w/log.txt" 2>&1
magick "$w"/view-{front,back,high-front,high-back}.png -background white -alpha remove +append "$here/guide-sheet.png"
cp "$w/guide-game.png" "$here/guide-game.png"
