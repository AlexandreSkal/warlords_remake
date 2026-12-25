#!/usr/bin/env bash
# Model and render level 3: render_level.sh <work folder on disk> <checkout with unreal SourceArt> <warlords-media> [scale]
# The four pictures at once, 8 threads each, about 2 minutes. Writes sheet.png and in-game.png.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); work=$1; shift; mkdir -p "$work"
nice blender -b --factory-startup --python-exit-code 1 -t 16 -P "$here/build_level.py" -- build "$work/level-3.blend" "${@:1:2}" > "$work/build.txt" 2>&1
draw() { nice blender -b "$work/level-3.blend" --python-exit-code 1 -t 8 -P "$here/build_level.py" -- "$1" "$work/$1.png" "${@:2}" > "$work/$1.txt" 2>&1; }
jobs=(); for v in front high-front high-back game; do draw $v "$@" & jobs+=($!); done
for j in "${jobs[@]}"; do wait "$j"; done
wide=$(magick identify -format '%[fx:w*2]' "$work/front.png")
magick \( "$work/front.png" -gravity center -background white -extent "${wide}x" \) \( "$work/high-front.png" "$work/high-back.png" +append \) \
  -background white -alpha remove -append +repage "$work/sheet.png"
magick "$work/game.png" -alpha off "$work/in-game.png"
