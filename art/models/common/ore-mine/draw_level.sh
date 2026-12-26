#!/usr/bin/env bash
# Pictures of the models of level 2 or 3 for the Hub (T395, T446): draw_level.sh <2|3> <models> <high models> <out dir> <dwarf.glb> [name:views ...]
# name: high, light, stage-1 or stage-2. Pictures that are there stay: delete them after a new model. JOBS at a time (2), 8 threads each.
# The battle picture of the finished mine has the flames of the concept, which are no part of the model.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); level=$1 models=$2 high=$3 out=$4 dwarf=$5; shift 5
[ $# -gt 0 ] || set -- {high,light}:{front,high,back} {high,light}:{gate,hoods,tub} $([ "$level" = 2 ] || echo {high,light}:bench) {stage-1,stage-2}:{front,high,back,gate,hoods,left} light:game stage-1:game stage-2:game
for job in "$@"; do
  name=${job%%:*} view=${job#*:} stage=3 fire= file=$models/ore-mine-level-$level-${job%%:*}.glb
  case $name in stage-*) stage=${name#stage-} ;; high) file=$high/ore-mine-level-$level-high.glb ;; esac
  [ "$view" != game ] || [ $stage != 3 ] || fire=fire
  mkdir -p "$out/$name"
  [ -f "$out/$name/$view.png" ] || echo "nice blender -b --factory-startup --python-exit-code 1 -t 8 -P $here/look.py -- $file $out/$name $view $stage 1 $dwarf 28 level-$level $fire > $out/$name/$view.txt 2>&1"
done | xargs -r -P "${JOBS:-2}" -d '\n' -n 1 bash -c
