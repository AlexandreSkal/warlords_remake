#!/usr/bin/env bash
# Pictures of the models, with the cameras, light and battle of the approved ones (T363):
#   draw.sh <work> <models> <checkout with unreal SourceArt> <warlords-media> [name=shot:scale ...]
# <models>/quarry-{high,light,stage-1,stage-2}.glb -> <work>/look/<name>/<shot>.png. Pictures that are there
# stay: delete <work>/look/<name> after a new model. LEVEL=level-3 (or level-2) draws quarry-level-3-*.glb with the cameras of
# that level (build_level.py, T405, T448). JOBS at a time (1), 6 threads each.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); drawer=$here/../../../concepts/common/quarry/character.py
level=${LEVEL:+$LEVEL-}; export which=${LEVEL:+--level ${LEVEL#level-}}; [ -z "$level" ] || drawer=${drawer%/*}/build_level.py
work=$1 models=$2 src=$3 media=$4; shift 4
mkdir -p "$work/look"
[ $# -gt 0 ] || set -- {high,light}={front,high-front,high-back}:1 {stage-1,stage-2}={front,high-front,high-back}:1 {light,stage-1,stage-2}=game:.94
for m in $(printf '%s\n' "$@" | cut -d= -f1 | sort -u); do
  mkdir -p "$work/look/$m"
  [ -f "$work/look/$m/m.blend" ] || blender -b --factory-startup --python-exit-code 1 -P "$here/stand.py" -- "$models/quarry-$level$m.glb" "$work/look/$m/m.blend" > "$work/look/$m/log.txt" 2>&1
done
printf '%s\n' "$@" | tr '=:' '  ' | xargs -P "${JOBS:-1}" -L 1 bash -c 'd=$1/look/$5; [ -f "$d/$6.png" ] || nice blender -b "$d/m.blend" --python-exit-code 1 -t 6 -P "$2" -- $which "$6" "$d/$6.png" "$3" "$4" "$7" > "$d/$6.txt" 2>&1' _ "$work" "$drawer" "$src" "$media"
