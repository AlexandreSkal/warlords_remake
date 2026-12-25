#!/usr/bin/env bash
# Four sides of the finished Quarry, and the ruin and half restored stage with theirs (T358):
#   render_stages.sh <work folder on disk> <checkout with unreal SourceArt> <warlords-media>
# JOBS pictures at a time (2), 12 threads each. Pictures that are there stay, so a stopped run goes
# on where it was; empty the folder after changing character.py or stages.py.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); work=$1; shift; mkdir -p "$work"; cd "$work"
[ -f quarry.blend ] || blender -b --factory-startup --python-exit-code 1 -P "$here/character.py" -- build "$work/quarry.blend" "$@" > build.txt 2>&1
for s in 1 2 3; do mkdir -p "stage-$s/views"; [ -f "stage-$s.blend" ] || blender -b quarry.blend --python-exit-code 1 -P "$here/stages.py" -- $s "$work/stage-$s.blend" > "stage-$s/log.txt" 2>&1 & done; wait
{ for v in game high-front high-back front; do for s in 1 2; do echo "$s $v"; done; done; for s in 1 2 3; do for v in front left back right; do echo "$s side-$v"; done; done; } |
  xargs -P "${JOBS:-2}" -L 1 bash -c '[ -f "stage-$4/$5.png" ] || nice blender -b stage-$4.blend --python-exit-code 1 -t 12 -P "$1/character.py" -- $5 "$PWD/stage-$4/$5.png" "$2" "$3" > "stage-$4/$5.txt" 2>&1' _ "$here" "$@"
for s in 1 2 3; do
  for v in front left back right; do magick "stage-$s/side-$v.png" -background white -alpha remove -alpha off "stage-$s/views/$v.png"; done
  [ $s = 3 ] && continue
  wide=$(magick identify -format '%[fx:w*2]' "stage-$s/front.png")  # laid out as the sheet of the concept
  magick \( "stage-$s/front.png" -gravity center -background white -extent "${wide}x" \) \( "stage-$s"/high-{front,back}.png +append \) \
    -background white -alpha remove -append +repage "stage-$s/sheet.png"
  magick "stage-$s/game.png" -alpha off "stage-$s/in-game.png"
done
python3 "$here/../crystal-mine/check_views.py" "$work"
