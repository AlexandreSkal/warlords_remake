#!/usr/bin/env bash
# Redraw one griffon on an enlarged part of the battle (T495); paste_battle.py puts both back:
# fix_battle.sh <glide|strike> <battle.png> <front.png> <new-part.png>
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
declare -A at=([glide]=480x270+590+230 [strike]=400x225+150+572)
part=$(mktemp "${TMPDIR:-/tmp}/griffon-part.XXXXXX.png")
magick "$2" -crop "${at[$1]}" +repage -resize 1672x941! "$part"
"$here/draw_character.sh" "$here/character-battle-$1-prompt.txt" "landscape 16:9" "$4" "$part" "$3"
