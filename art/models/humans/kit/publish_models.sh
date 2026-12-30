#!/usr/bin/env bash
# High and light models of a Human in the Hub, approved by the agent of T607 after looking at them:
#   publish_models.sh <unit> <dir of the high body> <dir of the light body> [<piece>=<dir>[:<dir of its light model>] ...]   without a piece: bare hands
# The body folders have body-high.glb or body-light.glb and v-front|left|back|right|corner.png. The folder of a piece (sword, shield, horse, wing) has
# <piece>-high.glb and <piece>-light.glb, or body-*.glb, and [v-]front|left|back|right.png. A drawing or view that is in the Hub already stays.
set -euo pipefail
root=$(cd "$(dirname "$0")/../../../.." && pwd); unit=$1 high=$2 light=$3; shift 3; pieces=("$@")
art() { node "$root/hub/server/art-cli.js" "$@"; }
new() { local st=$1 sl=$2 tool=$3 why=$4 from=$5 v f; shift 5; v=$(art add humans "$unit" "$st" "$sl" "$1" --from "$from" --author claude --tool "$tool" --verdict pass --reason "$why" | grep -o 'v[0-9][0-9][0-9]' | head -1); shift
  for f in "$@"; do [ ! -e "$f" ] || art add humans "$unit" "$st" "$sl" "$f" --version "$v" >/dev/null; done; art approve humans "$unit" "$st" "$sl" "$v" >/dev/null; echo "$st/$sl $v"; }
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT; mkdir "$tmp/high" "$tmp/light"
for f in front left back right corner; do for k in high light; do d=${!k}; [ ! -e "$d/v-$f.png" ] || cp "$d/v-$f.png" "$tmp/$k/$f.png"; done; done
has() { [ -d "$root/content/art/humans/$unit/$1" ] || grep -q "\"$1\"" "$root/content/art/humans/$unit/art.json"; }
pic() { [ -e "$1/$2.png" ] && echo "$1/$2.png" || echo "$1/v-$2.png"; }; glb() { [ -e "$1/$2-$3.glb" ] && echo "$1/$2-$3.glb" || echo "$1/body-$3.glb"; }
solid='{"provider":"blender","script":"art/models/humans/kit/make_gear.py"}' tripo='{"provider":"tripo","model":"v3.5-20261108"}' lights=()
for p in "${pieces[@]}"; do n=${p%%=*} d=${p#*=}; dl=${d#*:} d=${d%%:*}
  case $n in horse|wing) tool=$tripo;; *) tool=$solid;; esac
  mkdir -p "$tmp/$n"; for f in front left back right; do [ ! -e "$(pic "$d" $f)" ] || cp "$(pic "$d" $f)" "$tmp/$n/$f.png"; done
  has "concept/$n" || { cp "$tmp/$n/front.png" "$tmp/gear-$n.png"; new concept "$n" "$tool" "The $n apart" concept/character@v001 "$tmp/gear-$n.png"; }
  has "views/$n" || new views "$n" "$tool" "Every side of the $n" "concept/$n@v001" "$tmp/$n"/*.png
  cp "$(glb "$d" $n high)" "$tmp/$n/$n-high.glb"; cp "$(glb "$dl" $n light)" "$tmp/$n-light.glb"; lights+=("$tmp/$n-light.glb")
done
[ ${#pieces[@]} = 0 ] || art step humans "$unit" gear done --author claude | head -1 || true
new model body "$tripo" "Like the views from every side" views/body@v001 "$high/body-high.glb" "$tmp"/high/*.png
for p in "${pieces[@]}"; do n=${p%%=*}; case $n in horse|wing) tool=$tripo;; *) tool=$solid;; esac; new model "$n" "$tool" "Like its views" "views/$n@v001" "$tmp/$n/$n-high.glb"; done
art step humans "$unit" tripo done --author claude | head -1 || true
new model light '{"provider":"blender","script":"art/models/dwarves/hero-bodies/make_light.py"}' "Same look as the high model" model/body@v001 "$light/body-light.glb" ${lights[@]+"${lights[@]}"} "$tmp"/light/*.png; art step humans "$unit" light done --author claude | head -1 || true
