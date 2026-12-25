#!/usr/bin/env bash
# The three light models with their pictures: run_light.sh <out dir> [pixels] [together]
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); out=$1 px=${2:-4096}; mkdir -p "$out"
make() { nice blender -b --factory-startup --python-exit-code 1 -P "$here/make_light.py" -- "$out" "$@" > "$out/log-$1.txt" 2>&1 || { echo "FAILED $1: $out/log-$1.txt"; return 1; }; }
# In one run by default; "together" bakes the three pictures at the same time (3 x 10 threads, about 3 x 3 GB).
log=all
if [ "${3:-}" = together ]; then
  make color "$px" & a=$!; make orm "$px" & b=$!; make normal "$px" & c=$!
  wait $a; wait $b; wait $c
  log=keep
fi
make $log "$px"
grep -E '^(TRIANGLES|STATS|PICTURE used)' "$out/log-$log.txt" | cut -c1-120
