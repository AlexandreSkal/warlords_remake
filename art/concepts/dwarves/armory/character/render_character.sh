#!/usr/bin/env bash
# The two pictures of the final concept: render_character.sh <work folder> <warlords-media> [scale]
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); work=$1 media=$2 k=${3:-1}
mkdir -p "$work"
one() { nice blender -b --factory-startup --python-exit-code 1 -t 12 -P "$here/character.py" -- "$1" "$work" "$media" "$k" > "$work/log-${1%%,*}.txt" 2>&1 || { tail -20 "$work/log-${1%%,*}.txt"; return 1; }; }
one front,high,back & sheet=$!
one game & game=$!
wait $sheet; wait $game
magick "$work/front.png" "$work/high.png" "$work/back.png" -background white -alpha remove -alpha off +append "$work/sheet.png"
magick "$work/game.png" -alpha off "$work/in-game.png"
