#!/bin/sh
# run_high.sh <dir with the scans> <work dir>    pictures, model and check pictures of the high Citadel
set -e
cd "$(dirname "$0")"
mkdir -p "$2/pics" "$2/look"
[ -n "$SKIP_PAINT" ] || python3 -I high_paint.py "$1" "$2/pics"
blender -b --factory-startup --python-exit-code 1 -P make_high.py -- "$2/pics" "$2/high.glb" 2>&1 | grep -E 'SIZE|Error|bad|line' 
for part in sides close; do
  LOOK_PART=$part blender -b --factory-startup --python-exit-code 1 -P look.py -- "$2/high.glb" "$2/look" 0 2>&1 | grep -E 'STATS|Error' &
done
wait
