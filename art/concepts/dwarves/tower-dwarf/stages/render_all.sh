#!/usr/bin/env bash
# Every picture of the sides and stages: render_all.sh <work> <out_dir> <Smith Attack.glb> <Smith Walk.glb>
# Two at a time, 6 threads each, so that other work on this machine goes on.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); work=$1 out=$2 attack=$3 walk=$4
# A job whose last picture is there is not done again; empty <work> after a change of site.py.
job() { [ -f "$work/stage-$1/${2##*,}.png" ] || echo "mkdir -p $work/stage-$1; nice blender -b --factory-startup --python-exit-code 1 -t 6 -P $here/site.py -- $1 $2 $work/stage-$1 $3 $attack $walk > $work/log-$1-${2%%,*}.txt 2>&1 || { echo FAILED $1 $2; exit 255; }"; }
mkdir -p "$work"
f=flat-front,flat-left,flat-back,flat-right
{ job 1 $f .5; job 2 $f .5; job 1 game 1; job 2 game 1; job 1 high,rear 1; job 2 high,rear 1
  job 1 front,left 1; job 1 back,right 1; job 2 front,left 1; job 2 back,right 1; job 3 front,left 1; job 3 back,right 1; } | xargs -P 2 -d '\n' -n 1 bash -c
python3 "$here/compose.py" "$work" "$out"
python3 "$here/check_sides.py" "$work"
