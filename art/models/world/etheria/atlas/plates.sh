#!/usr/bin/env bash
# All plates of a region, a few in each run of Blender: plates.sh <region folder> <plates folder> <ppu> <plate pixels> <window> [samples]
# It can be stopped and started again: the plates that are there stay. Memory: 11 GB with six plates in a run (T716).
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
while :; do
  said="$("$here/../../../../../agents/with-ram.py" 12 -- blender -b --python-exit-code 3 --python "$here/render.py" -- "$1" --out "$2" --ppu "$3" --plates "$4" --window="$5" --samples "${6:-24}" 2>&1)" \
    || { tail -5 <<<"$said"; exit 1; }
  grep -E '^PLATE|peak' <<<"$said" || true
  ! grep -q 'ALL PLATES' <<<"$said" || break
done
