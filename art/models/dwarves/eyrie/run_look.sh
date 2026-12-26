#!/usr/bin/env bash
# Pictures of the models of a level for the Hub: run_look.sh <light dir or -> <high dir or -> <pictures dir> <warlords-media> <level> [scale] [jobs at a time]
set -euo pipefail
export TMPDIR=~/.cache/warlords-eyrie/tmp; mkdir -p "$TMPDIR"  # /tmp is memory on this PC and may be full
here=$(cd "$(dirname "$0")" && pwd); light=$1 high=$2 out=$3 media=$4 level=$5 k=${6:-1} jobs=${7:-3}; mkdir -p "$out"
job() { echo "nice blender -b --factory-startup --python-exit-code 1 -t 10 -P $here/look.py -- $1 $out/$2 $3 $4 $media $k > $out/log-$2-${4%%,*}.txt 2>&1 || { echo FAILED $2 $4; exit 255; }"; }
sides=front,left,back,right,high,rear close=nest,stripe,foot,rock
if [ "$level" = 1 ]; then n="" d="" w=3; else n=level-$level- d=level-$level- w=level-$level; fi
{ [ "$high" = - ] || job "$high/eyrie-${n}high.glb" "${d}high" $w $sides,$close
  [ "$light" = - ] || { job "$light/eyrie-${n}light.glb" "${d}light" $w $sides; job "$light/eyrie-${n}light.glb" "${d}light" $w $close; job "$light/eyrie-${n}light.glb" "${d}light" $w game
    [ "$level" != 1 ] || for s in 1 2; do job "$light/eyrie-stage-$s.glb" stage-$s $s $sides; job "$light/eyrie-stage-$s.glb" stage-$s $s game; done; }; } | xargs -r -P "$jobs" -d '\n' -n 1 bash -c
