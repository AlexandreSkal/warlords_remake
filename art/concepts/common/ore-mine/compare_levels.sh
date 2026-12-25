#!/usr/bin/env bash
# Levels side by side: compare_levels.sh <out.png> <in-game.png of each level, the lowest first>
# Every in-game.png is 28 m wide, so at one width they have one scale. The row below is as
# small as the mine is on the screen when the camera is far away.
set -euo pipefail
out=$1; shift
magick "$@" -resize 1920x -gravity center -crop 1250x1000+0+0 +repage +append \
  \( +clone -resize 25% -gravity center -background '#22251c' -extent "$((1250 * $#))x300" \) -append -alpha off "$out"
