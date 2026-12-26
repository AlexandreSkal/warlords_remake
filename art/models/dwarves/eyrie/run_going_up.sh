#!/bin/sh
# run_going_up.sh <mesh|glb|still|film|back> <level> <work dir with places-N.pickle> [<pictures> <dir of ground-*.png> <clips of the Smith>]
# From ../citadel-wbc2/. SIZE=50: half as large. mesh first (half a minute), then the others in any order. still: AT=".30,.56 .78,1" is one Blender for each group.
# Films use JOBS (2) Blenders and keep the frames already made.
cd "$(dirname "$0")" || exit 1
mode=$1; level=$2; work=$3; shift
B="nice blender -b --factory-startup --python-exit-code 1 -P make_going_up.py -- $mode"
say() { grep -E 'STATS|Error|line ' || true; }
case $mode in
  mesh|glb) $B "$@" 2>&1 | say ;;
  still) for a in $AT; do AT=$a $B "$@" 2>&1 | say & done; wait ;;
  *) n=${JOBS:-2}; i=1
     while [ "$i" -le "$n" ]; do PART=$i/$n $B "$@" 2>&1 | say & i=$((i + 1)); done; wait
     name=construction; [ "$level" -gt 1 ] && name=level-$level-upgrade
     [ "$mode" = back ] && name=$name-stop-and-back
     ffmpeg -v error -y -framerate 24 -i "$work/$mode-$level/frame-%04d.png" -c:v libx264 -crf 20 -preset slow -pix_fmt yuv420p -movflags +faststart "$work/$name.mp4" && echo "DONE $name" ;;
esac
