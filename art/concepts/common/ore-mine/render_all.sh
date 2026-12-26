#!/usr/bin/env bash
# The four sides of the Ore Mine and its two stages (T353): render_all.sh <out_dir> <dwarf.glb> [scale 0..1] [threads] [at a time] [level]
# Levels 3 (T390) and 2 (T437): build_level.py makes them; check with limit 12.2.
# The pictures that are there already are not made again. Then: ../gold-mine/check_views.py <out_dir> 11.2 foot vat
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); out=$1 dwarf=$2 q=${3:-1} threads=${4:-10} many=${5:-2} level=${6:-1}
make="$here/character.py --"; [ "$level" = 1 ] || make="$here/build_level.py -- $level"
sides=side-front,side-left,side-back,side-right
mkdir -p "$out"
job() { [ -f "$out/stage-$1/${2##*,}.png" ] || echo "nice blender -b --factory-startup --python-exit-code 1 -t $threads -P $make $2 $out/stage-$1 $q $dwarf $1 28 > $out/log-$1-$3.txt 2>&1"; }
{ job 3 $sides front-left-back-right; job 1 $sides front-left-back-right; job 2 $sides front-left-back-right; job 1 front,high,back sheet; job 2 front,high,back sheet
  job 1 game game; job 2 game game; } | xargs -r -P $many -d '\n' -n 1 bash -c
for s in 1 2 3; do
  mkdir -p "$out/stage-$s/views"
  for v in front left back right; do magick "$out/stage-$s/side-$v.png" -background white -alpha remove -alpha off "$out/stage-$s/views/$v.png"; done
  [ "$s" = 3 ] || "$here/compose.sh" "$out/stage-$s" "$out/stage-$s"
done
echo DONE
