#!/usr/bin/env bash
# Concept pictures of level 2 or 3: render_level.sh <textures> <out_dir> <2|3> <idle.glb> <walk.glb> [pixels] [samples] [threads]
# Two pictures at a time; writes sheet.png (front, front right corner, back left corner) and in-game.png.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); out=$2; mkdir -p "$out"; px=${6:-2048}
draw() { nice blender -b --factory-startup --python-exit-code 1 -t "${8:-10}" -P "$here/build_level.py" -- "$1" "$out" "$3" "$9" "${10}" "${7:-14}" "$4" "$5" > "$out/log-$9.txt" 2>&1 || { grep -E 'Error|line [0-9]' "$out/log-$9.txt"; exit 1; }; }
set -- "$1" "$2" "$3" "$4" "$5" "$px" "${7:-14}" "${8:-10}"
draw "$@" front,corner,rear $((px * 3 / 4)) & a=$!; draw "$@" game "$px" & b=$!; wait $a; wait $b
cd "$out"
magick front.png corner.png rear.png -background white -alpha remove -alpha off +append sheet.png
magick game.png -alpha off in-game.png
