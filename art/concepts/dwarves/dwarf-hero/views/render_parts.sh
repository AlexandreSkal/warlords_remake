#!/bin/bash
# Standard, hammer and head band of the Dwarf Hero from four sides, on white (T572).
#   render_parts.sh <textures> <out_dir> [pixels] [samples] [sides]
# <textures>: wood pictures of Poly Haven, as in ../../../common/solid.py
set -e
here=$(dirname "$(realpath "$0")"); out=$2; mkdir -p "$out"
for part in standard hammer headband; do
  list=; for side in ${5:-front left back right}; do list+="$part:$side,"; done
  nice blender -b --factory-startup --python-exit-code 1 -P "$here/build_parts.py" -- "$1" "$out" "${list%,}" "${3:-2048}" "${4:-32}" > "$out/$part.log" 2>&1 & jobs+=($!)
done
for j in "${jobs[@]}"; do wait "$j"; done
mogrify -background white -alpha remove -alpha off "$out"/{standard,hammer,headband}-*.png
