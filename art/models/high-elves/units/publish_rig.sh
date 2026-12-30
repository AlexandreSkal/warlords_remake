#!/usr/bin/env bash
# Joined model, rig and clips of a High Elf on foot in the Hub, for the owner to look at (T703): nothing is approved here.
#   publish_rig.sh <unit> <Name> <working dir>      it holds the files of join.py, rig.py, poses.py (poses.jpg), clips/ and films in r/; RIG=vNNN: only the clips; ONLY=Death: that clip
set -euo pipefail
root=$(cd "$(dirname "$0")/../../../.." && pwd); unit=$1 name=$2 d=$3; grep -q 'RESULT passed' "$d/verify.log" || { echo "verify.py did not pass"; exit 1; }
art() { node "$root/hub/server/art-cli.js" "$@"; }; kit='{"provider":"blender","settings":"art/models/humans/kit"}'
add() { art add high-elves "$unit" "$@" --author claude --tool "$kit" --verdict pass --reason "kit/verify.py passes; looked at" | grep -o 'v[0-9][0-9][0-9]' | head -1; }
more() { local st=$1 sl=$2 v=$3 f; shift 3; for f in "$@"; do art add high-elves "$unit" "$st" "$sl" "$f" --version "$v" >/dev/null; done; }
r=${RIG:-}
if [ -z "$r" ]; then
  cp "$d/p-f-T.png" "$d/joined.png"; cp "$d/poses.jpg" "$d/pose-test.jpg"
  v=$(add model assembled "$d/joined.png" --from model/light@v001 --note "One mesh, one texture set, what he wears and holds in place"); more model assembled "$v" "$d/$unit-joined.glb"
  r=$(add rig body "$d/pose-test.jpg" --from "model/assembled@$v" --note "Shared humanoid skeleton and the bones of what he holds"); more rig body "$r" "$d/$unit.glb" "$d/SK_$name.fbx" "$d/$unit.blend" "$d/grip.json"
fi
while IFS=: read -r c note; do
  [ -z "${ONLY:-}" ] || [ "$ONLY" = "$c" ] || continue
  slot=$(sed -E 's/([a-z])([A-Z])/\1-\2/g' <<<"$c" | tr A-Z a-z)
  a=$(add animation "$slot" "$d/r/$c-sheet.png" --from "rig/body@$r" --note "${note# }"); more animation "$slot" "$a" "$d/r/$c.mp4" "$d/clips/$c.glb" "$d/clips/A_${name}_$c.fbx"; echo "$unit $slot $a"
done < "$root/art/models/high-elves/$unit/animation/notes.txt"
