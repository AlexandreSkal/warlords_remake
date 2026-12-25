#!/usr/bin/env bash
# Four sides of level 3, and its ruin and half restored stage with theirs (T400):
#   render_stages_level.sh <work folder on disk> <checkout with unreal SourceArt> <warlords-media>
# As render_stages.sh. Needs <work folder>/level.blend from render_level.sh 3. JOBS pictures at a time;
# pictures that are there stay: empty the stage folders after changing stages_level.py.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); work=$1; shift; cd "$work"
for s in 1 2 3; do mkdir -p "stage-$s/views"; [ -f "stage-$s.blend" ] || blender -b level.blend --python-exit-code 1 -P "$here/stages_level.py" -- $s "$work/stage-$s.blend" > "stage-$s/log.txt" 2>&1; done
{ for v in game corner rear; do for s in 1 2; do echo "$s $v"; done; done; for s in 1 2 3; do for v in front left back right; do echo "$s side-$v"; done; done; } |
  xargs -P "${JOBS:-1}" -L 1 bash -c '[ -f "stage-$4/$5.png" ] || nice blender -b stage-$4.blend --python-exit-code 1 -t 12 -P "$1/build_level.py" -- 3 $5 "$PWD/stage-$4/$5.png" "$2" "$3" > "stage-$4/$5.txt" 2>&1' _ "$here" "$@"
for s in 1 2 3; do
  for v in front left back right; do magick "stage-$s/side-$v.png" -background white -alpha remove -alpha off "stage-$s/views/$v.png"; done
  [ $s = 3 ] && continue
  magick "stage-$s"/{side-front,corner,rear}.png -background white -alpha remove -alpha off -resize 1360x1360 +append "stage-$s/sheet.png"
  magick "stage-$s/game.png" -alpha off "stage-$s/in-game.png"
done
python3 "$here/check_views.py" "$work" 12
