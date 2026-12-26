#!/usr/bin/env bash
# The four sides of level 2 or 3 and its two stages (T391, T423): render_level_sides.sh <textures> <out_dir> <2|3> <idle.glb> <walk.glb> [pixels] [samples] [threads] [at a time]
# Pictures that are there already are not made again. Then: check_views.py <out_dir> 12.6 (level 2: 12.3)
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); tex=$1 out=$2 level=$3 idle=$4 walk=$5 px=${6:-2048} sm=${7:-14} threads=${8:-10} many=${9:-3}
mkdir -p "$out"
job() { [ -f "$out/stage-$1/${2##*,}.png" ] || echo "nice blender -b --factory-startup --python-exit-code 1 -t $threads -P $here/build_level.py -- $tex $out/stage-$1 $level-$1 $2 $px $sm $idle $walk > $out/log-$1-$3.txt 2>&1"; }
sides=side-front,side-left,side-back,side-right
{ for s in 3 1 2; do job $s $sides front-left-back-right; done; for s in 1 2; do job $s game game; job $s front,corner,rear sheet; done; } | xargs -r -P "$many" -d '\n' -n 1 bash -c
for s in 1 2 3; do
  cd "$out/stage-$s"; mkdir -p views
  for v in front left back right; do magick side-$v.png -background white -alpha remove -alpha off views/$v.png; done
  [ $s = 3 ] || { magick front.png corner.png rear.png -background white -alpha remove -alpha off +append sheet.png; magick game.png -alpha off in-game.png; }
done
echo DONE
