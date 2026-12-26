#!/usr/bin/env bash
# Pictures of the models for the Hub: run_look.sh <light dir or -> <high dir or -> <pictures dir> <warlords-media> [scale] [jobs at a time]
set -euo pipefail
export TMPDIR=~/.cache/warlords-trading-post/tmp; mkdir -p "$TMPDIR"  # /tmp is memory on this PC and may be full
here=$(cd "$(dirname "$0")" && pwd); light=$1 high=$2 out=$3 media=$4 k=${5:-1} jobs=${6:-2}; mkdir -p "$out"
job() { echo "nice blender -b --factory-startup --python-exit-code 1 -t 10 -P $here/look.py -- $1 $out/$2 $3 $4 $media $k > $out/log-$2-${4%%,*}.txt 2>&1 || { echo FAILED $2 $4; exit 255; }"; }
{ sides=front,left,high,rear close=crown,gate,window,wares
  [ "$high" = - ] || job "$high/trading-post-high.glb" high 3 $sides,$close
  [ "$light" = - ] || { job "$light/trading-post-light.glb" light 3 $sides,$close; job "$light/trading-post-light.glb" light 3 game
    for s in 1 2; do job "$light/trading-post-stage-$s.glb" stage-$s $s $sides; job "$light/trading-post-stage-$s.glb" stage-$s $s game; done; }; } | xargs -r -P "$jobs" -d '\n' -n 1 bash -c
