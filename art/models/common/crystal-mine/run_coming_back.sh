#!/bin/sh
# run_coming_back.sh <shade|touch|glb|still|film|back> <work dir with pieces.npz> [<pictures of make_mine.py> <warlords-media> <checkout with unreal SourceArt>] [level-3|level-2]
# shade first, then the others in any order. still: AT=".30,.56 .78,1" is one Blender for each group. Films use four and keep frames already made; JOBS=2 for fewer at once.
cd "$(dirname "$0")" || exit 1
mode=$1; shift
B="nice blender -b --factory-startup --python-exit-code 1 -P make_coming_back.py -- $mode"
say() { grep -E 'STATS|Error|line ' || true; }
case $mode in
  shade) for i in 1 2 3; do $B "$@" $i 2>&1 | say & done; wait ;;
  glb|touch) $B "$@" 2>&1 | say ;;
  still) for a in $AT; do AT=$a $B "$@" 2>&1 | say & done; wait ;;
  *) n=${JOBS:-4}; for i in $(seq $n); do PART=$i/$n $B "$@" 2>&1 | say & done; wait
     name=construction; [ "$mode" = back ] && name=stop-and-back
     ffmpeg -v error -y -framerate 24 -i "$1/$mode/frame-%04d.png" -c:v libx264 -crf 20 -preset slow -pix_fmt yuv420p -movflags +faststart "$1/$name.mp4" ;;
esac
