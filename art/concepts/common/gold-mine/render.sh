#!/usr/bin/env bash
# One process for each picture: render.sh <textures> <out_dir> <stage> <pictures,...> [pixels] [samples] [threads]
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); tex=$1 out=$2 stage=$3; mkdir -p "$out"
nice blender -b --factory-startup --python-exit-code 1 -t "${7:-8}" -P "$here/build_mine.py" -- "$tex" "$out" "$stage" "$4" "${5:-2048}" "${6:-40}" "${@:8}" 2>&1 | grep -E 'Error|File|line [0-9]|BUILT|PIECES|SIZE|DWARF' || true
