#!/bin/bash
# Every part of the Catapult from four sides, and the whole machine, on white (T494).
#   render_parts.sh <textures> <out_dir> [pixels] [samples]
# Three Blenders at once share the processors: 26 minutes at 2048 on a busy PC without a GPU.
set -e
here=$(dirname "$(realpath "$0")"); out=$2; mkdir -p "$out"
sides() { for part in "$@"; do for side in front left back right; do printf '%s:%s,' "$part" "$side"; done; done; }
render() {
  local log=$1 list=$2; shift 2
  blender -b --factory-startup --python-exit-code 1 -P "$here/build_machine.py" -- "$1" "$out" "${list%,}" "${3:-2048}" "${4:-40}" > "$out/$log.log" 2>&1
}
render whole "all:front,all:left,all:back,all:right,corner,rear,body:corner,body:rear" "$@" & a=$!
render big "$(sides body arm winch)" "$@" & b=$!
render small "$(sides wheel weight sling ball)" "$@" & c=$!
wait $a; wait $b; wait $c
mogrify -background white -alpha remove -alpha off "$out"/*.png
