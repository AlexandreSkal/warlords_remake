#!/bin/bash
# Put the pieces and views of the Dwarf Hero in the Hub as review (T572): add_to_hub.sh <folder of the finished pictures>
set -e
dir=$(realpath "$1"); cd "$(dirname "$(realpath "$0")")/../../../../.."
cli() { node hub/server/art-cli.js "$@"; }
tmp=$(mktemp -d); trap 'rm -r "$tmp"' EXIT
piece() {  # slot, title, provider, script, verdict, reason
  local tool="{\"provider\":\"$3\",\"prompt\":\"art/concepts/dwarves/dwarf-hero/views/$4\",\"references\":[\"concept/character v001\"]}"
  local file="$tmp/gear-$1.png" side; [ "$1" = body ] && file="$tmp/body-tpose-front.png"
  cp "$dir/$1-front.png" "$file"
  cli add dwarves dwarf-hero concept "$1" "$file" --author claude --title "$2" --from concept/character@v001 --tool "$tool" --verdict "$5" --reason "$6"
  for side in front left back right; do
    cp "$dir/$1-$side.png" "$tmp/$side.png"
    if [ $side = front ]; then cli add dwarves dwarf-hero views "$1" "$tmp/$side.png" --author claude --title "$2" --from "concept/$1@v001" --tool "$tool" --verdict "$5" --reason "$6"
    else cli add dwarves dwarf-hero views "$1" "$tmp/$side.png" --version v001; fi
  done
}
D="OpenAI ImageGen (Codex)"; B="Blender Cycles"
piece body "Corpo em T-pose" "$D" "body-*-prompt.txt" soft_fail "Matches VA02. From the side the point of the collar ends 2.5 cm lower and the shoulder fin 2 cm lower than from the front. The right side is the left one mirrored."
piece standard "Estandarte" "$B" "build_parts.py" soft_fail "All parts of VA02 at its sizes; the cloth has softer folds and the metal is plainer than in the drawing."
piece hammer "Martelo de guerra" "$B" "build_parts.py" pass "Matches VA02, turned upright; a stone on each cheek."
piece headband "Faixa de aço" "$B" "build_parts.py" pass "Matches VA02; measured on the bare head of the body."
