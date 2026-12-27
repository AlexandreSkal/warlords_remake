#!/usr/bin/env bash
# The high detail model: run_high.sh <out dir> [pixels] [parts at a time, 1]
set -euo pipefail
export TMPDIR=~/.cache/warlords-trading-post/tmp; mkdir -p "$TMPDIR"  # /tmp is memory on this PC and may be full
here=$(cd "$(dirname "$0")" && pwd); out=$1 px=${2:-4096}; mkdir -p "$out"
export here out px
make() { nice blender -b --factory-startup --python-exit-code 1 -P "$here/make_high.py" -- "$out" "$@" > "$out/log-$1.txt" 2>&1 || { echo "FAILED $1: $out/log-$1.txt"; return 255; }; }
export -f make
printf '%s\n' walls roof small | xargs -P "${3:-1}" -I{} bash -c 'make {} "$px"'
make join; grep -E '^(TRIANGLES|DONE)' "$out/log-join.txt"
