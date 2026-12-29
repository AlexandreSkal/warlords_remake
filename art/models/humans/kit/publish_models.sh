#!/usr/bin/env bash
# High and light models of a Human in the Hub, approved by the agent of T607 after looking at them:
#   publish_models.sh <unit> <dir of the high body> <dir of the light body> [<piece> <dir of the piece> <what the piece is>]   without a piece: bare hands
# The body folders have body-high.glb or body-light.glb and v-front|left|back|right|corner.png; the piece folder <piece>-high.glb, <piece>-light.glb and front|left|back|right.png.
set -euo pipefail
root=$(cd "$(dirname "$0")/../../../.." && pwd); unit=$1 high=$2 light=$3 piece=${4:-} pd=${5:-} what=${6:-}
art() { node "$root/hub/server/art-cli.js" "$@"; }
new() { local st=$1 sl=$2 tool=$3 why=$4 from=$5 v f; shift 5; v=$(art add humans "$unit" "$st" "$sl" "$1" --from "$from" --author claude --tool "$tool" --verdict pass --reason "$why" | grep -o 'v[0-9][0-9][0-9]' | head -1); shift
  for f in "$@"; do [ ! -e "$f" ] || art add humans "$unit" "$st" "$sl" "$f" --version "$v" >/dev/null; done; art approve humans "$unit" "$st" "$sl" "$v" >/dev/null; echo "$st/$sl $v"; }
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT; mkdir "$tmp/high" "$tmp/light"
for f in front left back right corner; do for k in high light; do d=${!k}; [ ! -e "$d/v-$f.png" ] || cp "$d/v-$f.png" "$tmp/$k/$f.png"; done; done
if [ -n "$piece" ]; then
solid="{\"provider\":\"blender\",\"script\":\"art/models/humans/$unit/light/make_$piece.py\"}"
cp "$pd/front.png" "$tmp/gear-$piece.png"
new concept "$piece" "$solid" "$what" concept/character@v001 "$tmp/gear-$piece.png"; art step humans "$unit" gear done --author claude | head -1 || true
new views "$piece" "$solid" "$what" "concept/$piece@v001" "$pd/front.png" "$pd/left.png" "$pd/back.png" "$pd/right.png"
fi
new model body '{"provider":"tripo","model":"v3.5-20261108"}' "Like the views from every side" views/body@v001 "$high/body-high.glb" "$tmp"/high/*.png
[ -z "$piece" ] || new model "$piece" "$solid" "Solid" "views/$piece@v001" "$pd/$piece-high.glb"
art step humans "$unit" tripo done --author claude | head -1 || true
new model light '{"provider":"blender","script":"art/models/dwarves/hero-bodies/make_light.py"}' "Same look as the high model" model/body@v001 "$light/body-light.glb" "$pd/$piece-light.glb" "$tmp"/light/*.png; art step humans "$unit" light done --author claude | head -1 || true
