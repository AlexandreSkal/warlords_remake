#!/usr/bin/env bash
# The three light models with their pictures: run_light.sh <out dir> [pixels] [pictures at a time, 3]
set -euo pipefail
export TMPDIR=~/.cache/warlords-trading-post/tmp; mkdir -p "$TMPDIR"  # /tmp is memory on this PC and may be full
here=$(cd "$(dirname "$0")" && pwd); out=$1 px=${2:-4096}; mkdir -p "$out"
export here out px
make() { nice blender -b --factory-startup --python-exit-code 1 -P "$here/make_light.py" -- "$out" "$1" "$px" > "$out/log-$1.txt" 2>&1 || { echo "FAILED $1: $out/log-$1.txt"; return 255; }; }
export -f make
make shape
printf '%s\n' color orm normal | xargs -P "${3:-3}" -I{} bash -c 'make {}'
make keep
grep -hE '^(TRIANGLES|STATS|PICTURE used)' "$out"/log-{shape,keep}.txt | sort -u | cut -c1-140
