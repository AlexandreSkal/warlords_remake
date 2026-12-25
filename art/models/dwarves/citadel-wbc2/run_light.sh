#!/usr/bin/env bash
# The light models of one level with their pictures: run_light.sh <out dir> <level> [pixels] [together]
# "together" bakes the three pictures at the same time: only when the PC has about 12 GB free.
set -euo pipefail
export TMPDIR=~/.cache/warlords-citadel-solid/tmp; mkdir -p "$TMPDIR"  # /tmp is memory on this PC and may be full
here=$(cd "$(dirname "$0")" && pwd); out=$1 level=$2 px=${3:-4096}; mkdir -p "$out"
make() { nice blender -b --factory-startup --python-exit-code 1 -P "$here/make_light.py" -- "$out" "$level" "$@" > "$out/log-$level-$1.txt" 2>&1 || { echo "FAILED $1: $out/log-$level-$1.txt"; return 1; }; }
log=all
if [ "${4:-}" = together ]; then
  make color "$px" & a=$!; make orm "$px" & b=$!; make normal "$px" & c=$!
  wait $a; wait $b; wait $c
  log=keep
fi
make $log "$px"
grep -E '^(TRIANGLES|STATS|PICTURE used)' "$out/log-$level-$log.txt" | cut -c1-120
