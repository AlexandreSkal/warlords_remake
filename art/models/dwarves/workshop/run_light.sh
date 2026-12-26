#!/usr/bin/env bash
# The three light models with their pictures: run_light.sh <out dir> [pixels]
set -euo pipefail
export TMPDIR=~/.cache/warlords-workshop/tmp; mkdir -p "$TMPDIR"  # /tmp is memory on this PC and may be full
here=$(cd "$(dirname "$0")" && pwd); out=$1 px=${2:-4096}; mkdir -p "$out"
nice blender -b --factory-startup --python-exit-code 1 -P "$here/make_light.py" -- "$out" "$px" > "$out/log.txt" 2>&1 || { echo "FAILED: $out/log.txt"; exit 1; }
grep -E '^(TRIANGLES|STATS|PICTURE used)' "$out/log.txt" | cut -c1-120
