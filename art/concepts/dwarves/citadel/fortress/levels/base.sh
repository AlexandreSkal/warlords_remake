#!/bin/sh
# Puts the owner's own pixels back over the widened level 1, with a soft edge.
#   base.sh <widened.png> <character v005 in-game.png> <out.png>
set -e
magick "$1" -resize 1920x1080! \( "$2" -resize 1425x \( +clone -alpha extract -fill black -colorize 100 -fill white \
  -draw "rectangle 45,45 1379,760" -blur 0x14 \) -alpha off -compose CopyOpacity -composite \) \
  -compose over -geometry +264+250 -composite -depth 8 "$3"
