#!/usr/bin/env bash
# Pictures of one level for the Hub: run_look.sh <light dir> <high dir or -> <pictures dir> <warlords-media> <level> [scale] [jobs at a time]
set -euo pipefail
export TMPDIR=~/.cache/warlords-citadel-solid/tmp; mkdir -p "$TMPDIR"  # /tmp is memory on this PC and may be full
here=$(cd "$(dirname "$0")" && pwd); light=$1 high=$2 out=$3 media=$4 n=$5 k=${6:-1} jobs=${7:-2}; mkdir -p "$out"
name=citadel-level-$n; [ "$n" = 1 ] && name=citadel
job() { echo "nice blender -b --factory-startup --python-exit-code 1 -t 10 -P $here/look.py -- $1 $out/$2 $n $3 $4 $media $k > $out/log-$2-${4%%,*}.txt 2>&1 || { echo FAILED $2 $4; exit 255; }"; }
{ sides=front,left,high,rear close=crown,gate,windows,foot
  [ "$high" = - ] || job "$high/$name-high.glb" "high-$n" 3 $sides,$close
  job "$light/$name-light.glb" "light-$n" 3 $sides,$close; job "$light/$name-light.glb" "light-$n" 3 game
  [ "$n" -gt 1 ] || for s in 1 2; do job "$light/citadel-stage-$s.glb" stage-$s $s $sides; job "$light/citadel-stage-$s.glb" stage-$s $s game; done; } | xargs -r -P "$jobs" -d '\n' -n 1 bash -c
