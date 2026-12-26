#!/usr/bin/env bash
# Pictures of the models of level 2 or 3, as draw.sh, with the cameras and the battle of build_level.py (T406, T453):
#   draw_level.sh <2|3> <work> <models> <checkout with unreal SourceArt> <warlords-media> [name=shot:scale ...]
# <models>/crystal-mine-level-<n>-{high,light,stage-1,stage-2}.glb -> <work>/look/<name>/<shot>.png. Pictures that are
# there stay: delete <work>/look/<name> after a new model. JOBS at a time (1), 6 threads each.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); export N=$1; level=$here/../../../concepts/common/crystal-mine/build_level.py
work=$2 models=$3 src=$4 media=$5; shift 5
[ $# -gt 0 ] || set -- {high,light}={front,high-front,high-back}:1 {stage-1,stage-2}={side-front,corner,rear}:.5 {light,stage-1,stage-2}=game:.94
for m in $(printf '%s\n' "$@" | cut -d= -f1 | sort -u); do
  mkdir -p "$work/look/$m"
  [ -f "$work/look/$m/m.blend" ] || blender -b --factory-startup --python-exit-code 1 -P "$here/stand.py" -- "$models/crystal-mine-level-$N-$m.glb" "$work/look/$m/m.blend" > "$work/look/$m/log.txt" 2>&1
done
printf '%s\n' "$@" | tr '=:' '  ' | xargs -P "${JOBS:-1}" -L 1 bash -c 'd=$1/look/$5; [ -f "$d/$6.png" ] || nice blender -b "$d/m.blend" --python-exit-code 1 -t 6 -P "$2" -- $N "$6" "$d/$6.png" "$3" "$4" "$7" > "$d/$6.txt" 2>&1' _ "$work" "$level" "$src" "$media"
