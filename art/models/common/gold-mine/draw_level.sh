#!/usr/bin/env bash
# Pictures of the models of level 3 for the Hub (T397): draw_level.sh <models> <high models> <out dir> <textures> <idle.glb> <walk.glb>
# Pictures that are there stay: delete them after a new model. JOBS at a time (4), 6 threads each.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); models=$1 high=$2 out=$3 tex=$4 idle=$5 walk=$6
run() { echo "nice blender -b --factory-startup --python-exit-code 1 -t 6 -P $here/$1 > $2 2>&1"; }
mkdir -p "$out"/{high,light,stage-1,stage-2}
{ for n in high light stage-1 stage-2; do
    file=$models/gold-mine-level-3-$n.glb; [ $n != high ] || file=$high/gold-mine-level-3-high.glb
    [ -f "$out/$n/heap.png" ] || run "look.py -- $file $out/$n front,corner,rear,gear,cart,decks,yard,heap" "$out/$n/look.txt"
    case $n in light) s=3 ;; stage-*) s=${n#*-} ;; *) continue ;; esac
    [ -f "$out/$n/game.png" ] || run "game.py -- $file $tex $out/$n/game.png $s $idle $walk 2048" "$out/$n/game.txt"
  done; } | xargs -r -P "${JOBS:-4}" -d '\n' -n 1 bash -c
cd "$out"
flat() { magick "$@"; }
for n in high light stage-1 stage-2; do
  flat $n/{front,corner,rear}.png -background white -alpha remove -alpha off +append $n-sheet.png
  flat $n/{gear,cart,decks,yard,heap}.png -background white -alpha remove -alpha off -resize 900x +append $n-close-ups.png
  [ $n = high ] || flat $n/game.png -alpha off $n-in-game.png
done
flat high-sheet.png light-sheet.png -resize 2400x -append high-and-light.png
