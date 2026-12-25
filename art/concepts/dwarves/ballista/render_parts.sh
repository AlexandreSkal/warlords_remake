#!/bin/bash
# Every part of the Ballista from four sides, and the whole machine, on white (T305).
#   render_parts.sh <textures> <out_dir> [pixels] [samples]   (about 15 minutes at 2048 without a GPU)
set -e
here=$(dirname "$(realpath "$0")"); out=$2; mkdir -p "$out"
list=front,corner,rear,all:left,all:back,all:right,body:corner,body:rear
for part in body stock bow winch wheel bolt; do
  for side in front left back right; do list+=,$part:$side; done
done
blender -b --factory-startup -P "$here/build_front.py" -- "$1" "$out" "$list" "${3:-2048}" "${4:-40}"
mogrify -background white -alpha remove -alpha off "$out"/*.png
