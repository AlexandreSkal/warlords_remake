#!/bin/sh
# Joins level-1.png to level-5.png of a folder in one labelled sheet.
#   sheet.sh <dir>
set -e
set -- "$1" "$1/tmp"; mkdir -p "$2"
for n in 1 2 3 4 5; do magick "$1/level-$n.png" -gravity center -crop 76%x100%+0+0 +repage "$2/$n.png"; done
montage -font /usr/share/fonts/TTF/DejaVuSans.ttf -pointsize 40 -fill white -background '#222' \
  -label 'Nível 1' "$2/1.png" -label 'Nível 2' "$2/2.png" -label 'Nível 3' "$2/3.png" \
  -label 'Nível 4' "$2/4.png" -label 'Nível 5' "$2/5.png" \
  -tile 2x -geometry 1100x+8+8 -depth 8 "$1/levels-sheet.png"
rm -r "$2"
