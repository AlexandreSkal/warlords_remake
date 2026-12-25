#!/usr/bin/env bash
# Join the renders of character.py: compose.sh <folder with front, high, back, game .png> <out folder>
set -euo pipefail
mkdir -p "$2"
for v in front high back; do magick "$1/$v.png" -background white -alpha remove -trim +repage "$2/.$v.png"; done
# One scale for all, so only trim; the feet of the front view stand on the line of the others' lowest point.
magick "$2/.front.png" "$2/.high.png" "$2/.back.png" -background white -gravity south -bordercolor white -border 45x0 +append -gravity center -bordercolor white -border 45x70 -alpha off "$2/sheet.png"
magick "$1/game.png" -alpha off "$2/in-game.png"
rm "$2"/.{front,high,back}.png
