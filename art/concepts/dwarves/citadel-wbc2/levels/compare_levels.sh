#!/usr/bin/env bash
# The five levels side by side at one scale: compare_levels.sh <work folder of render_all.sh> <out.png>
# Above from the game camera, below as small as on the screen when the camera is far away.
set -euo pipefail
cd "$1"
magick 1/high.png 2/high.png 3/high.png 4/high.png 5/high.png -background white -alpha remove -alpha off -gravity south -extent 1280x1480 +append -resize 50% \
  \( +clone -resize 25% -gravity center -background white -extent 3200x260 \) -append +repage "$2"
