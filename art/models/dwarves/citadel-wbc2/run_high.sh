#!/usr/bin/env bash
# The high detail model of one level: run_high.sh <out dir> <level> [pixels] [parts at a time, 1]
set -euo pipefail
export TMPDIR=~/.cache/warlords-citadel-solid/tmp; mkdir -p "$TMPDIR"  # /tmp is memory on this PC and may be full
here=$(cd "$(dirname "$0")" && pwd); out=$1 level=$2 px=${3:-4096}; mkdir -p "$out"
export here out level px
make() { nice blender -b --factory-startup --python-exit-code 1 -P "$here/make_high.py" -- "$out" "$level" "$@" > "$out/log-$level-$1.txt" 2>&1 || { echo "FAILED $1: $out/log-$level-$1.txt"; return 255; }; }
export -f make
printf '%s\n' walls domes small | xargs -P "${4:-1}" -I{} bash -c 'make {} "$px"'
make join; grep -E '^(TRIANGLES|DONE)' "$out/log-$level-join.txt"
