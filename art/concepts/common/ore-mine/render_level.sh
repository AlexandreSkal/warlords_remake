#!/usr/bin/env bash
# Concept pictures of a level: render_level.sh <3|2> <out_dir> <dwarf.glb> [scale 0..1] [threads for each picture]
# The four pictures at once; writes sheet.png and in-game.png. The dwarf is animation/idle/v002/Idle.glb of the Infantry.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); out=$2; mkdir -p "$out"
jobs=()
for v in front high back game; do
  nice blender -b --factory-startup --python-exit-code 1 -t "${5:-8}" -P "$here/build_level.py" -- "$1" $v "$out" "${4:-1}" "$3" > "$out/log-$v.txt" 2>&1 & jobs+=($!)
done
for j in "${jobs[@]}"; do wait "$j" || { grep -hE 'Error|line [0-9]' "$out"/log-*.txt; exit 1; }; done
"$here/compose.sh" "$out" "$out"
