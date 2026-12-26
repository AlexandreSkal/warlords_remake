#!/usr/bin/env bash
# The high detail model of a level: run_high.sh <out dir> <level 1..3> [pixels]
set -euo pipefail
export TMPDIR=~/.cache/warlords-eyrie/tmp; mkdir -p "$TMPDIR"  # /tmp is memory on this PC and may be full
here=$(cd "$(dirname "$0")" && pwd); out=$1 level=$2 px=${3:-4096}; mkdir -p "$out"; "$here/solid.sh"
nice blender -b --factory-startup --python-exit-code 1 -P "$here/make_high.py" -- "$out" "$level" "$px" > "$out/log-$level.txt" 2>&1 || { echo "FAILED: $out/log-$level.txt"; exit 1; }
grep -E '^(TRIANGLES|DONE)' "$out/log-$level.txt"
