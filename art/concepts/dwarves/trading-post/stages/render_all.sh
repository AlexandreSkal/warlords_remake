#!/usr/bin/env bash
# Every picture of the sides and stages: render_all.sh <work> <out_dir> <warlords-media> [jobs at a time] [threads each]
# A job whose last picture is there is not done again; empty <work> after a change of stages.py.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); work=$1 out=$2 media=$3 jobs=${4:-4} threads=${5:-7}
job() { [ -f "$work/stage-$1/${2##*,}.png" ] || echo "mkdir -p $work/stage-$1; nice blender -b --factory-startup --python-exit-code 1 -t $threads -P $here/stages.py -- $1 $2 $work/stage-$1 $media $3 > $work/log-$1-${2%%,*}.txt 2>&1 || { echo FAILED $1 $2; exit 255; }"; }
mkdir -p "$work"
f=flat-front,flat-left,flat-back,flat-right
{ job 1 game 1; job 2 game 1; job 1 high,rear 1; job 2 high,rear 1; job 1 $f .5; job 2 $f .5
  for s in 1 2 3; do job $s front,left 1; job $s back,right 1; done; job 3 front-clear,yard 1; } | xargs -r -P "$jobs" -d '\n' -n 1 bash -c
white() { magick "$1" -background white -alpha remove -alpha off "$2"; }
for s in 1 2 3; do
  v=$out/views-stage-$s; [ $s = 3 ] && v=$out/views-body
  mkdir -p "$v"
  for side in front left back right; do white "$work/stage-$s/$side.png" "$v/$side.png"; done
  [ $s = 3 ] && { for p in front-clear yard; do white "$work/stage-3/$p.png" "$v/$p.png"; done; continue; }
  c=$out/concept-stage-$s; mkdir -p "$c"
  magick "$work/stage-$s/high.png" "$work/stage-$s/rear.png" -background white -alpha remove -alpha off +append "$c/sheet.png"
  magick "$work/stage-$s/game.png" -alpha off "$c/in-game.png"
done
python3 "$here/check_sides.py" "$work"
