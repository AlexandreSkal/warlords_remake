#!/usr/bin/env bash
# Joined model, rig and clips of a Human in the Hub, approved by the agent of T607 after looking at them:
#   publish.sh <unit> <Name> <rig dir> <clips dir> <films dir>
# notes of the clips: ../<unit>/animation/notes.txt, one "<Clip>: <note>" per line.
set -euo pipefail
root=$(cd "$(dirname "$0")/../../../.." && pwd); unit=$1 name=$2 rig=$3 clips=$4 film=$5
grep -q 'RESULT passed' "$clips/verify.txt" || { echo "verify.py did not pass"; exit 1; }
art() { node "$root/hub/server/art-cli.js" "$@"; }
kit='{"provider":"blender","settings":"art/models/humans/kit"}'
add() { art add humans "$unit" "$@" --author claude --tool "$kit" --verdict pass --reason "kit/verify.py passes; looked at" | grep -o 'v[0-9][0-9][0-9]' | head -1; }
more() { local st=$1 sl=$2 v=$3 f; shift 3; for f in "$@"; do [ ! -e "$f" ] || art add humans "$unit" "$st" "$sl" "$f" --version "$v" >/dev/null; done; }
r=${RIG:-}                                                        # RIG=vNNN: only the clips, on a rig that is already in the Hub
if [ -z "$r" ]; then
v=$(add model assembled "$rig/joined.png" --from model/light@v001 --note "One mesh, one texture set, the hand closed round the piece"); more model assembled "$v" "$rig/$unit-joined.glb"; art approve humans "$unit" model assembled "$v" >/dev/null
r=$(add rig body "$film/pose-test.png" --from "model/assembled@$v" --note "Shared humanoid skeleton and the bones of the piece"); more rig body "$r" "$rig/$unit.glb" "$rig/SK_$name.fbx" "$rig/$unit.blend" "$rig/grip.json"; art approve humans "$unit" rig body "$r" >/dev/null
fi
art step humans "$unit" blender done --author claude | head -1 || true  # already done when a unit is published again
while IFS=: read -r c note; do
  [ -z "${ONLY:-}" ] || [ "$ONLY" = "$c" ] || continue           # ONLY=Convert: that clip alone
  slot=$(sed -E 's/([a-z])([A-Z])/\1-\2/g' <<<"$c" | tr A-Z a-z)
  a=$(add animation "$slot" "$film/$c-sheet.png" --from "rig/body@$r" --note "${note# }"); more animation "$slot" "$a" "$film/$c.mp4" "$film/$c-vs-wbc2.mp4" "$clips/$c.glb" "$clips/A_${name}_$c.fbx"; art approve humans "$unit" animation "$slot" "$a" >/dev/null; echo "$slot $a"
done < "$root/art/models/humans/$unit/animation/notes.txt"
art step humans "$unit" animation done --author claude | head -1 || true
