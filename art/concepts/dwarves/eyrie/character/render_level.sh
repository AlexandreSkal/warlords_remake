#!/usr/bin/env bash
# Model and render one level: render_level.sh <1|2|3> <work folder on disk> <warlords-media> [scale] [views] [skin of the rock]
# Three parts, then the pictures, each in a Blender of its own at the same time. Writes sheet.png and in-game.png.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); level=$1 work=$2 media=$3 k=${4:-1} views=${5:-front high back game}; mkdir -p "$work"
run() { local log=$work/$1.txt; shift; nice blender -b --factory-startup --python-exit-code 1 "$@" > "$log" 2>&1 || { tail -20 "$log"; return 1; }; }
wait_all() { for j in "${jobs[@]}"; do wait "$j"; done; jobs=(); }
jobs=()
for part in ${PARTS-rock nests stones}; do run "$part" -P "$here/eyrie.py" -- build "$level" "$work" "$part" "${6:-.024}" & jobs+=($!); done
wait_all
for v in $views; do run "$v" -t 8 -P "$here/eyrie.py" -- "$v" "$level" "$work/$v.png" "$media" "$work" "$k" & jobs+=($!); done
wait_all
if [ "$views" = "front high back game" ]; then
  magick "$work/front.png" "$work/high.png" "$work/back.png" -background white -alpha remove -alpha off +append +repage "$work/sheet.png"
  magick "$work/game.png" -alpha off "$work/in-game.png"
fi
