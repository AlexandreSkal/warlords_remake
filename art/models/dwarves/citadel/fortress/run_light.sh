#!/bin/sh
# run_light.sh <pictures of high_paint.py> <work dir>    picture, the three light models and their check pictures
# SKIP_BAKE=1 keeps the picture: enough after a change of shape that adds no chart and changes no size.
set -e
cd "$(dirname "$0")"
B="blender -b --factory-startup --python-exit-code 1 -P"
mkdir -p "$2/tex" "$2/look"
if [ -z "$SKIP_BAKE" ]; then
  rm -f "$2"/tex/*.npy
  # One at a time: each needs 4 GB, and the machine also runs other things.
  $B light_bake.py -- "$1" "$2/tex" color surface glow NORMAL AO 2>&1 | grep --line-buffered -E 'READY|BAKED|Error|line'
  $B light_bake.py -- "$1" "$2/tex" 2>&1 | grep -E 'MISSED|DONE|Error|line'
fi
for n in light stage-1 stage-2; do
  (
    $B make_light.py -- "$2/tex" "$2" $n 2>&1 | grep -E 'STATS|Error|line'
    mkdir -p "$2/look/$n"
    LOOK_AS_IS=1 $B look.py -- "$2/citadel-fortress-$n.glb" "$2/look/$n" 0 2>&1 | grep -E 'Error|line' || true
  ) &
done
wait
