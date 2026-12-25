#!/usr/bin/env bash
# Redraw the gliding eagle on an enlarged part of the battle and paste it back (T321):
# fix_battle_wing.sh <battle.png> <sheet.png> <VA01 in-game.png> <out.png>
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); w=$(mktemp -d "${TMPDIR:-/tmp}/eagle-wing.XXXXXX")
crop=400x225+616+217
magick "$1" -crop $crop +repage -resize 1672x941! "$w/crop.png"
magick "$3" -crop $crop +repage -resize 1672x941! "$w/before.png"
"$here/draw_character.sh" "$here/character-battle-wing-prompt.txt" "landscape 16:9" "$w/new.png" "$w/crop.png" "$2" "$w/before.png"
magick "$w/new.png" -resize 400x225! "$w/small.png"
magick -size 400x225 xc:black -fill white -draw "roundrectangle 14,14 385,210 16,16" -blur 0x5 "$w/mask.png"
magick "$1" \( "$w/small.png" "$w/mask.png" -alpha off -compose CopyOpacity -composite \) -geometry +616+217 -compose Over -composite "$4"
