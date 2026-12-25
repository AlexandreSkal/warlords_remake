#!/usr/bin/env bash
# Four sides of the finished Crystal Mine, and the ruin and half restored stage with theirs (T346):
#   render_stages.sh <work folder on disk> <checkout with unreal SourceArt> <warlords-media>
# Needs <work folder>/mine.blend from draw_character.sh. JOBS pictures at a time (1: each takes
# some GB and others render on this PC too), 8 threads each. Pictures that are there stay, so a
# stopped run goes on where it was; empty the stage folders after changing stages.py.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); work=$1; shift; cd "$work"
for s in 1 2 3; do mkdir -p "stage-$s/views"; [ -f "stage-$s.blend" ] || blender -b mine.blend --python-exit-code 1 -P "$here/stages.py" -- $s "$work/stage-$s.blend" > "stage-$s/log.txt" 2>&1 ; done
{ for v in game corner rear; do for s in 1 2; do echo "$s $v"; done; done; for s in 1 2 3; do for v in front left back right; do echo "$s side-$v"; done; done; } |
  xargs -P "${JOBS:-1}" -L 1 bash -c '[ -f "stage-$4/$5.png" ] || nice blender -b stage-$4.blend --python-exit-code 1 -t 8 -P "$1/character.py" -- $5 "$PWD/stage-$4/$5.png" "$2" "$3" > "stage-$4/$5.txt" 2>&1' _ "$here" "$@"
for s in 1 2 3; do
  for v in front left back right; do magick "stage-$s/side-$v.png" -background white -alpha remove -alpha off "stage-$s/views/$v.png"; done
  [ $s = 3 ] && continue
  magick "stage-$s"/{side-front,corner,rear}.png -background white -alpha remove -alpha off -resize 1360x1360 +append "stage-$s/sheet.png"
  magick "stage-$s/game.png" -alpha off "stage-$s/in-game.png"
done
python3 "$here/check_views.py" "$work"
