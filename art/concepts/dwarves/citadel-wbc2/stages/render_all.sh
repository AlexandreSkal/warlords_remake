#!/usr/bin/env bash
# Sides of the five levels and the two stages: render_all.sh <work> <out_dir> <warlords-media> [levels, 12345] [threads each]
# JOBS at a time (default 3), to leave the PC to others. A job whose last picture is there is not done again;
# empty <work> after a change of stages.py. Level 1 brings the stages with it.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); work=$1 out=$2 media=$3 levels=${4:-12345} threads=${5:-9}
job() { d=$work/$1-$2; [ -f "$d/${3##*,}.png" ] || echo "mkdir -p $d; nice blender -b --factory-startup --python-exit-code 1 -t $threads -P $here/stages.py -- $1 $2 $3 $d $media $4 > $d/log-${3%%,*}.txt 2>&1 || { echo FAILED $1 $2 $3; exit 255; }"; }
f=flat-front,flat-left,flat-back,flat-right
for n in $(grep -o . <<< "$levels"); do
  job "$n" 3 front,left,back,right,props 1
  [ "$n" = 1 ] || continue
  for s in 1 2; do job 1 $s front,left,back,right 1; job 1 $s high,rear 1; job 1 $s $f .5; job 1 $s game 1; done
done | xargs -r -P "${JOBS:-3}" -d '\n' -n 1 bash -c
white() { magick "$1" -background white -alpha remove -alpha off "$2"; }
for n in $(grep -o . <<< "$levels"); do
  v=$out/views-level-$n; [ "$n" = 1 ] && v=$out/views-body
  mkdir -p "$v"
  for p in front left back right props; do white "$work/$n-3/$p.png" "$v/$p.png"; done
  [ "$n" = 1 ] || continue
  for s in 1 2; do
    v=$out/views-stage-$s c=$out/concept-stage-$s; mkdir -p "$v" "$c"
    for p in front left back right; do white "$work/1-$s/$p.png" "$v/$p.png"; done
    magick "$work/1-$s/high.png" "$work/1-$s/rear.png" -background white -alpha remove -alpha off +append "$c/sheet.png"
    magick "$work/1-$s/game.png" -alpha off "$c/in-game.png"
  done
done
python3 "$here/check_sides.py" "$work"
