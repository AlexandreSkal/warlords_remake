#!/bin/sh
# run_coming_back.sh <shade|glb|still|film|back> <work dir with pieces.npz> [<pictures of make_mine.py> [<idle.glb> <checkout with unreal SourceArt> <warlords-media>]] [level-2|level-3]
# shade first, then the others in any order. still: AT=".30,.56 .78,1" is one Blender for each group. Films use JOBS Blenders (2, about 2 GB each) and keep frames already made.
cd "$(dirname "$0")" || exit 1
mode=$1; shift
B="blender -b --factory-startup --python-exit-code 1 -P make_coming_back.py -- $mode"
say() { grep -E 'STATS|Error|line ' || true; }
case $mode in
  shade) for i in 1 2 3; do $B "$@" $i 2>&1 | say & done; wait ;;
  glb) $B "$@" 2>&1 | say ;;
  still) for a in $AT; do AT=$a $B "$@" 2>&1 | say & done; wait ;;
  *) j=${JOBS:-2}; for i in $(seq $j); do PART=$i/$j $B "$@" 2>&1 | say & done; wait
     name=construction; [ "$mode" = back ] && name=stop-and-back
     ffmpeg -v error -y -framerate 24 -i "$1/$mode/frame-%04d.png" -c:v libx264 -crf 20 -preset slow -pix_fmt yuv420p -movflags +faststart "$1/$name.mp4" ;;
esac
