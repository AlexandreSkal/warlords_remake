#!/usr/bin/env bash
# Model and render the final concept (T341): draw_character.sh <work folder on disk> <checkout with unreal SourceArt> <warlords-media>
# Two pictures at a time, to leave memory for the others who work on this PC.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); work=$1; shift; mkdir -p "$work"
blender -b --factory-startup --python-exit-code 1 -t 8 -P "$here/character.py" -- build "$work/mine.blend" "$@"
draw() { blender -b "$work/mine.blend" --python-exit-code 1 -t 8 -P "$here/character.py" -- "$1" "$work/$1.png" "${@:2}"; }
draw front "$@" & a=$!; draw high-front "$@" & b=$!; wait $a; wait $b
draw high-back "$@" & a=$!; draw game "$@" & b=$!; wait $a; wait $b
magick "$work"/{front,high-front,high-back}.png -background white -alpha remove +append "$work/sheet.png"
magick "$work/game.png" -alpha off "$work/in-game.png"
