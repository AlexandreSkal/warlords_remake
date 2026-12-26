#!/usr/bin/env bash
# The approved solids of the three levels, made once by character/eyrie.py: solid.sh. They stay in ~/.cache/warlords-eyrie
# (or $EYRIE_PARTS), p1, p2 and p3. Delete them after a change of eyrie.py; stock (pad of straw, sheaves, slabs) is only for level 1.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); parts=${EYRIE_PARTS:-~/.cache/warlords-eyrie}
for l in 1 2 3; do
  mkdir -p "$parts/p$l"
  for part in rock nests stones stock; do
    [ -f "$parts/p$l/$part.blend" ] || [ "$l$part" = 2stock ] || [ "$l$part" = 3stock ] ||
      echo "nice blender -b --factory-startup --python-exit-code 1 -P $here/../../../concepts/dwarves/eyrie/character/eyrie.py -- build $l $parts/p$l $part > $parts/p$l/$part.txt 2>&1 || { echo FAILED $l $part; exit 255; }"
  done
done | xargs -r -P 2 -d '\n' -n 1 bash -c
