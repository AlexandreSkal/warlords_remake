#!/usr/bin/env bash
# The high detail model: run_high.sh <out dir> [pixels] [together]
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); out=$1 px=${2:-4096}; mkdir -p "$out"
make() { nice blender -b --factory-startup --python-exit-code 1 -P "$here/make_high.py" -- "$out" "$@" > "$out/log-$1.txt" 2>&1 || { echo "FAILED $1: $out/log-$1.txt"; return 1; }; }
if [ "${3:-}" = together ]; then  # 3 x 10 threads, about 3 x 3 GB
  make walls "$px" & a=$!; make domes "$px" & b=$!; make small "$px" & c=$!
  wait $a; wait $b; wait $c
else
  for part in walls domes small; do make $part "$px"; done
fi
make join; grep -E '^(TRIANGLES|DONE)' "$out/log-join.txt"
