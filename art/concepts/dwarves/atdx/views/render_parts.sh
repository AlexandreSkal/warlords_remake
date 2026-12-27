#!/bin/bash
# Throne, standard, pole, hammer and shield of the Titan from four sides, on white (T518).
#   render_parts.sh <textures> <out_dir> [pixels] [samples]      about 10 minutes on 32 threads
set -e
here=$(dirname "$(realpath "$0")"); out=$2; mkdir -p "$out"
sides() { for part in "$@"; do for side in front left back right; do printf '%s:%s,' "$part" "$side"; done; done; }
render() { nice blender -b --factory-startup --python-exit-code 1 -P "$here/build_parts.py" -- "$tex" "$out" "${2%,}" "$px" "$smp" > "$out/$1.log" 2>&1; }
tex=$1 px=${3:-2048} smp=${4:-24}
render a "$(sides throne)throne:corner,throne:rear" & a=$!
render b "$(sides seat pole)" & b=$!
render c "$(sides hammer shield standard)" & c=$!
wait $a; wait $b; wait $c
mogrify -background white -alpha remove -alpha off "$out"/*.png
