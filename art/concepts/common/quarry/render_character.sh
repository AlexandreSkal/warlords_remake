#!/usr/bin/env bash
# Model and render the final concept (T344): render_character.sh <work folder on disk> <checkout with unreal SourceArt> <warlords-media> [scale]
# Two pictures at a time, to leave memory for the others who work on this PC.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); work=$1; shift; mkdir -p "$work"
blender -b --factory-startup --python-exit-code 1 -t 16 -P "$here/character.py" -- build "$work/quarry.blend" "${@:1:2}"
draw() { blender -b "$work/quarry.blend" --python-exit-code 1 -t 12 -P "$here/character.py" -- "$1" "$work/$1.png" "${@:2}"; }
draw front "$@" & a=$!; draw high-front "$@" & b=$!; wait $a; wait $b
draw high-back "$@" & a=$!; draw game "$@" & b=$!; wait $a; wait $b
wide=$(magick identify -format '%[fx:w*2]' "$work/front.png")
magick \( "$work/front.png" -gravity center -background white -extent "${wide}x" \) \( "$work/high-front.png" "$work/high-back.png" +append \) \
  -background white -alpha remove -append +repage "$work/sheet.png"
magick "$work/game.png" -alpha off "$work/in-game.png"
