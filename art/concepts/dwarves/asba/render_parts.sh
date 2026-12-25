#!/bin/bash
# Every part of the Battering Ram but the head from four sides, and the whole machine (T337).
#   render_parts.sh <textures> <out_dir> [pixels] [samples]   (no GPU needed; two Blenders side by side)
# One Blender for the whole machine takes much memory: do not start more when others work on this PC.
# The whole machine keeps its clear background for machine_sides.py.
set -e
here=$(dirname "$(realpath "$0")"); out=$(realpath -m "$2"); mkdir -p "$out"; tex=$1; px=${3:-2048}; n=${4:-24}
draw() { blender -b --factory-startup --python-exit-code 1 -t 12 -P "$here/build_parts.py" -- "$tex" "$out" "$@" > "$out/${1%%:*}.log" 2>&1; }
sides() { echo "$1:front,$1:left,$1:back,$1:right"; }
(draw "$(sides body),body:face,body:corner,body:rear" "$px" "$n" && draw "$(sides wheel)" "$px" "$n") & one=$!
(draw "$(sides log),$(sides sling)" "$px" "$n" && draw "$(sides all)" 1300 "$n") & two=$!
wait $one; wait $two
for part in body wheel log sling; do mogrify -background white -alpha remove -alpha off "$out/$part"-*.png; done
grep -h PICTURE "$out"/*.log | sort
