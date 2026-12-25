#!/bin/sh
# run_going_up.sh <mesh|glb|still|film|back> <pictures of light_bake.py> <work dir> [<dir with ground_*.jpg> <clips of the Smith>]
# mesh first, then the others in any order. still: AT=".30,.56 .78,1" is one Blender for each group. Films use four and keep frames already made.
cd "$(dirname "$0")" || exit 1
mode=$1; shift
B="blender -b --factory-startup --python-exit-code 1 -P make_going_up.py -- $mode"
say() { grep -E 'STATS|Error|line ' || true; }
case $mode in
  mesh|glb) $B "$@" 2>&1 | say ;;
  still) for a in $AT; do AT=$a $B "$@" 2>&1 | say & done; wait ;;
  *) for i in 1 2 3 4; do PART=$i/4 $B "$@" 2>&1 | say & done; wait
     name=construction; [ "$mode" = back ] && name=stop-and-back
     ffmpeg -v error -y -framerate 24 -i "$2/$mode/frame-%04d.png" -c:v libx264 -crf 20 -preset slow -pix_fmt yuv420p -movflags +faststart "$2/$name.mp4" ;;
esac
