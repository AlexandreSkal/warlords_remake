#!/bin/sh
# run_going_up.sh <mesh|glb|still|film|back> <work dir with places.pickle> [<pictures of make_light.py> <dir of ground-*.png> <clips of the Smith>]
# mesh first (half a minute), then the others in any order. SIZE=50: half as large. still: AT=".30,.56 .78,1" is one Blender for each group. Films use JOBS (4) Blenders and keep frames already made.
cd "$(dirname "$0")" || exit 1
mode=$1; shift
B="nice blender -b --factory-startup --python-exit-code 1 -P make_going_up.py -- $mode"
say() { grep -E 'STATS|Error|line ' || true; }
case $mode in
  mesh|glb) $B "$@" 2>&1 | say ;;
  still) for a in $AT; do AT=$a $B "$@" 2>&1 | say & done; wait ;;
  *) n=${JOBS:-4}; for i in $(seq "$n"); do PART=$i/$n $B "$@" 2>&1 | say & done; wait
     name=construction; [ "$mode" = back ] && name=stop-and-back
     ffmpeg -v error -y -framerate 24 -i "$1/$mode/frame-%04d.png" -c:v libx264 -crf 20 -preset slow -pix_fmt yuv420p -movflags +faststart "$1/$name.mp4" ;;
esac
