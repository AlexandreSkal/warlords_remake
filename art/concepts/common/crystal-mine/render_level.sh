#!/usr/bin/env bash
# Model and render a larger level (T396): render_level.sh <3|2> <work folder on disk> <checkout with unreal SourceArt> <warlords-media> [scale 0..1]
# Two pictures at a time, to leave memory for the others who work on this PC.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); level=$1 work=$2; shift 2; mkdir -p "$work"
nice blender -b --factory-startup --python-exit-code 1 -t 8 -P "$here/build_level.py" -- "$level" build "$work/level.blend" "$1" "$2" > "$work/build.txt" 2>&1 || { tail -20 "$work/build.txt"; exit 1; }
draw() { nice blender -b "$work/level.blend" --python-exit-code 1 -t 12 -P "$here/build_level.py" -- "$level" "$1" "$work/$1.png" "${@:2}" > "$work/$1.txt" 2>&1 || { tail -20 "$work/$1.txt"; return 1; }; }
draw front "$@" & a=$!; draw high-front "$@" & b=$!; wait $a; wait $b
draw high-back "$@" & a=$!; draw game "$@" & b=$!; wait $a; wait $b
magick "$work"/{front,high-front,high-back}.png -background white -alpha remove -alpha off +append "$work/sheet.png"
magick "$work/game.png" -alpha off "$work/in-game.png"
