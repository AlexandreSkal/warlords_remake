#!/usr/bin/env bash
# Levels side by side: compare_levels.sh <out.png> <in-game.png of each level, the lowest first>
# All pictures have one camera, so one scale. The row below is as small as on a far camera.
set -euo pipefail
out=$1; shift
magick "$@" -crop 900x1040+580+0 +repage +append \
  \( +clone -resize 25% -gravity center -background '#22251c' -extent "$((900 * $#))x300" \) -append -alpha off "$out"
