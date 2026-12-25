#!/usr/bin/env bash
# The three levels side by side: compare_levels.sh <level 2 in-game.png> <level 3 in-game.png> <out.png>
# Every in-game.png is 28 m wide, so at one width they have one scale. The row below is as
# small as the mine is on the screen when the camera is far away.
set -euo pipefail
root=$(cd "$(dirname "$0")/../../../.." && pwd)
magick "$root/content/art/common/gold-mine/concept/character/v001/in-game.png" "$1" "$2" -resize 1500x -gravity center -crop 1000x0+0+0 +repage \
  -background '#22251c' -gravity south +append \( +clone -resize 25% -gravity center -background '#22251c' -extent 3000x420 \) -append "$3"
