#!/usr/bin/env bash
# Pictures of the models of level 2 or 3 for the Hub (T430, T397): draw_level.sh <2|3> <models> <high models> <out dir> <textures> <idle.glb> <walk.glb>
# Pictures that are there stay: delete them after a new model. JOBS at a time (4), 6 threads each.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); level=$1 models=$2 high=$3 out=$4 tex=$5 idle=$6 walk=$7
run() { echo "nice blender -b --factory-startup --python-exit-code 1 -t 6 -P $here/$1 > $2 2>&1"; }
mkdir -p "$out"/{high,light,stage-1,stage-2}
{ for n in high light stage-1 stage-2; do
    file=$models/gold-mine-level-$level-$n.glb; [ $n != high ] || file=$high/gold-mine-level-$level-high.glb
    [ -f "$out/$n/heap.png" ] || run "look.py -- $file $out/$n front,corner,rear,gear,cart,decks,yard,heap" "$out/$n/look.txt"
    case $n in light) s=3 ;; stage-*) s=${n#*-} ;; *) continue ;; esac
    [ -f "$out/$n/game.png" ] || run "game.py -- $file $tex $out/$n/game.png $s $idle $walk 2048" "$out/$n/game.txt"
  done; } | xargs -r -P "${JOBS:-4}" -d '\n' -n 1 bash -c
cd "$out"
flat() { magick "$@"; }
for n in high light stage-1 stage-2; do
  flat $n/{front,corner,rear}.png -background white -alpha remove -alpha off +append $n-sheet.png
  gear=$n/gear.png; case $level$n in 2stage-*) gear= ;; esac  # the wheels are not up there
  flat $gear $n/{cart,decks,yard,heap}.png -background white -alpha remove -alpha off -resize 900x +append $n-close-ups.png
  [ $n = high ] || flat $n/game.png -alpha off $n-in-game.png
done
flat high-sheet.png light-sheet.png -resize 2400x -append high-and-light.png
