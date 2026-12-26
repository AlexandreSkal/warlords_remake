#!/usr/bin/env bash
# Model and render level 3, or level 2 with LEVEL=2 before it: render_level.sh <work folder on disk> <checkout with unreal SourceArt> <warlords-media> [scale]
# The four pictures at once, 8 threads each, about 2 minutes; JOBS=2 draws two at a time when memory is short. Writes sheet.png and in-game.png.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); work=$1; shift; mkdir -p "$work"; level=${LEVEL:-3}
nice blender -b --factory-startup --python-exit-code 1 -t 16 -P "$here/build_level.py" -- --level "$level" build "$work/level-$level.blend" "${@:1:2}" > "$work/build.txt" 2>&1
export here work level
draw() { nice blender -b "$work/level-$level.blend" --python-exit-code 1 -t 8 -P "$here/build_level.py" -- --level "$level" "$1" "$work/$1.png" "${@:2}" > "$work/$1.txt" 2>&1; }
export -f draw
printf '%s\n' front high-front high-back game | xargs -P "${JOBS:-4}" -I{} bash -c 'draw "$@"' _ {} "$@"
wide=$(magick identify -format '%[fx:w*2]' "$work/front.png")
magick \( "$work/front.png" -gravity center -background white -extent "${wide}x" \) \( "$work/high-front.png" "$work/high-back.png" +append \) \
  -background white -alpha remove -append +repage "$work/sheet.png"
magick "$work/game.png" -alpha off "$work/in-game.png"
