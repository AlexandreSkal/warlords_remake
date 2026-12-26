#!/usr/bin/env bash
# The four sides of level 3 (T399), or level 2 with LEVEL=2 before it (T438), and its ruin and half restored stage with theirs:
#   render_level_sides.sh <work folder on disk> <checkout with unreal SourceArt> <warlords-media>
# JOBS pictures at a time (3), 10 threads each. Pictures that are there stay, so a stopped run goes
# on where it was; empty the folder after changing character.py, build_level.py or stages_level.py.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); work=$1; shift; mkdir -p "$work"; cd "$work"; level=${LEVEL:-3}; export level
[ -f "level-$level.blend" ] || blender -b --factory-startup --python-exit-code 1 -P "$here/build_level.py" -- --level "$level" build "$work/level-$level.blend" "$@" > build.txt 2>&1
for s in 1 2 3; do mkdir -p "stage-$s/views"; [ -f "stage-$s.blend" ] || blender -b "level-$level.blend" --python-exit-code 1 -P "$here/stages_level.py" -- $s "$work/stage-$s.blend" > "stage-$s/log.txt" 2>&1 & done; wait
{ for v in front left back right; do echo "3 side-$v"; done; for v in high-front high-back front game side-front side-left side-back side-right; do for s in 1 2; do echo "$s $v"; done; done; } |
  xargs -P "${JOBS:-3}" -L 1 bash -c '[ -f "stage-$4/$5.png" ] || nice blender -b stage-$4.blend --python-exit-code 1 -t 10 -P "$1/build_level.py" -- --level $level $5 "$PWD/stage-$4/$5.png" "$2" "$3" > "stage-$4/$5.txt" 2>&1' _ "$here" "$@"
for s in 1 2 3; do
  for v in front left back right; do magick "stage-$s/side-$v.png" -background white -alpha remove -alpha off "stage-$s/views/$v.png"; done
  [ $s = 3 ] && continue
  wide=$(magick identify -format '%[fx:w*2]' "stage-$s/front.png")  # laid out as the sheet of the concept
  magick \( "stage-$s/front.png" -gravity center -background white -extent "${wide}x" \) \( "stage-$s"/high-{front,back}.png +append \) \
    -background white -alpha remove -append +repage "stage-$s/sheet.png"
  magick "stage-$s/game.png" -alpha off "stage-$s/in-game.png"
done
python3 "$here/../crystal-mine/check_views.py" "$work" 12
