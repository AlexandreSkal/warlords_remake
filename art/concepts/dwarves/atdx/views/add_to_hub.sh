#!/bin/bash
# Put the pieces and views of the Titan in the Hub as review (T518): add_to_hub.sh <folder of the finished pictures>
set -e
dir=$(realpath "$1"); cd "$(dirname "$(realpath "$0")")/../../../../.."
cli() { node hub/server/art-cli.js "$@"; }
tmp=$(mktemp -d)
piece() {  # slot, title, provider, scripts, verdict, reason, extra pictures...
  local slot=$1 title=$2 src=$1 tool; [ "$slot" = body ] && src=king
  tool="{\"provider\":\"$3\",\"prompt\":\"art/concepts/dwarves/atdx/views/$4\",\"references\":[\"concept/character v001\"]}"
  local file="$tmp/gear-$slot.png"; case $slot in body|bearer) file="$tmp/$slot-tpose-front.png";; esac
  cp "$dir/$src-front.png" "$file"
  cli add dwarves atdx concept "$slot" "$file" --author claude --title "$title" --from concept/character@v001 --tool "$tool" --verdict "$5" --reason "$6"
  local extra; for extra in "${@:7}"; do cli add dwarves atdx concept "$slot" "$dir/$extra" --version v001; done
  local version=() side
  for side in front left back right; do
    cp "$dir/$src-$side.png" "$tmp/$side.png"
    if [ $side = front ]; then cli add dwarves atdx views "$slot" "$tmp/$side.png" --author claude --title "$title" --from "concept/$slot@v001" --tool "$tool" --verdict "$5" --reason "$6"
    else cli add dwarves atdx views "$slot" "$tmp/$side.png" --version v001; fi
  done
}
D="OpenAI ImageGen (Codex)"; B="Blender Cycles"
piece body "Rei em T-pose" "$D" "king-*-prompt.txt" soft_fail "The hanging end of the sash is longer from the side and behind than from the front. Hair, back of the mantle and heels are ours."
piece bearer "Carregador em T-pose" "$D" "bearer-*-prompt.txt" pass "Matches VA02; the arm rings are on his left arm, mirror him for the other side."
piece helmet "Elmo alado" "$D" "helmet-*-prompt.txt" pass "Matches VA02; the right side is the left one mirrored."
piece hammer "Martelo de guerra" "$B" "build_parts.py" pass "Matches VA02; emblem on both faces."
piece shield "Escudo do carregador" "$B" "build_parts.py" pass "Matches VA02; the inside is ours."
piece throne "Trono e plataforma" "$B" "build_parts.py" soft_fail "All parts are there at the sizes of the front of VA02; the wood is plainer than in the drawing." throne-corner.png throne-rear.png throne-sides.png
piece standard "Estandarte" "$B" "build_parts.py" pass "Matches VA02."
piece pole "Vara de carregar" "$B" "build_parts.py" pass "Matches VA02; used twice."
