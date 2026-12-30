#!/usr/bin/env bash
# The same as publish_rig.sh for riders and beasts (T703): publish_rider.sh <unit> <Name> <rig dir> <clips dir> <films dir> <verify.log>
# joined.jpg (one view) and pose-test.jpg are pictures in the rig dir; RIG=vNNN: only the clips; ONLY=Death: that clip. Nothing is approved here.
set -euo pipefail
root=$(cd "$(dirname "$0")/../../../.." && pwd); unit=$1 name=$2 rig=$3 clips=$4 film=$5; grep -q 'RESULT passed' "$6" || { echo "the check did not pass"; exit 1; }
art() { node "$root/hub/server/art-cli.js" "$@"; }; kit='{"provider":"blender","settings":"'"${KIT:-art/models/humans/kit}"'"}'
add() { art add high-elves "$unit" "$@" --author claude --tool "$kit" --verdict pass --reason "the check of the clips passes; looked at" | grep -o 'v[0-9][0-9][0-9]' | head -1; }
more() { local st=$1 sl=$2 v=$3 f; shift 3; for f in "$@"; do [ ! -e "$f" ] || art add high-elves "$unit" "$st" "$sl" "$f" --version "$v" >/dev/null; done; }
r=${RIG:-}
if [ -z "$r" ]; then
  v=$(add model assembled "$rig/joined.jpg" --from model/light@v001 --note "${JOINED:-One mesh, one texture set}"); more model assembled "$v" "$rig/$unit-joined.glb"
  r=$(add rig body "$rig/pose-test.jpg" --from "model/assembled@$v" --note "${BONES:-Skeleton of the kit}"); more rig body "$r" "$rig/$unit.glb" "$rig/SK_$name.fbx" "$rig/$unit.blend" "$rig/grip.json"
fi
while IFS=: read -r c note; do
  [ -z "${ONLY:-}" ] || [ "$ONLY" = "$c" ] || continue
  slot=$(sed -E 's/([a-z])([A-Z])/\1-\2/g' <<<"$c" | tr A-Z a-z)
  a=$(add animation "$slot" "$film/$c-sheet.png" --from "rig/body@$r" --note "${note# }"); more animation "$slot" "$a" "$film/$c.mp4" "$clips/$c.glb" "$clips/A_${name}_$c.fbx"; echo "$unit $slot $a"
done < "$root/art/models/high-elves/$unit/animation/notes.txt"
