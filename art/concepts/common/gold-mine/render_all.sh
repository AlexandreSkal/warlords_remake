#!/usr/bin/env bash
# Every picture of the Gold Mine and its stages: render_all.sh <textures> <out_dir> <idle.glb> <walk.glb> [pixels] [samples]
# Two at a time, about 20 minutes without a GPU; JOIN_ONLY=1 only joins what is there; sheet.png joins front, front right corner and back left corner.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); tex=$1 out=$2 idle=$3 walk=$4 px=${5:-2048} sm=${6:-14}
job() { echo "$here/render.sh $tex $out/stage-$1 $1 $2 $3 $sm 10 $idle $walk > $out/log-$1-${2//,/-}.txt"; }
mkdir -p "$out"
s=front,left,back,right
[ -n "${JOIN_ONLY:-}" ] || { job 3 $s $px; job 1 corner,rear $((px * 2 / 3)); job 2 corner,rear $((px * 2 / 3)); job 1 game $px; job 2 game $px; job 1 $s $px; job 2 $s $px; job 3 corner,rear $((px * 2 / 3)); } | xargs -P 2 -d '\n' -n 1 bash -c
for s in 1 2 3; do
  cd "$out/stage-$s"
  magick front.png corner.png rear.png -background white -alpha remove -alpha off -resize 1360x1360 +append sheet.png
  mkdir -p views; for v in front left back right; do magick $v.png -background white -alpha remove -alpha off views/$v.png; done
  [ ! -f game.png ] || cp game.png in-game.png
done
echo DONE
