#!/bin/sh
# Pictures of one model, one Blender per view, all at once: look.sh <model.glb> <out prefix> <view of show.py> ...
# Two views of the same name need different prefixes.
here=$(dirname "$0"); src=$1; out=$2; shift 2
for v in "$@"; do blender -b -P "$here/../../aaeg/light/show.py" -- "$src" "$out" "$v" >/dev/null 2>&1 & done; wait
