#!/usr/bin/env bash
# draw.sh <out folder>: sheet.png, then in-game.png with it, by Codex ImageGen; the base prompt of the race stands before each. Exit 75: image limit.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../../../../.." && pwd); art=$root/content/art/orcs/goblin-shaman/concept/character/v001; mkdir -p "$1"; out=$(realpath "$1")
one() {
  [ ! -s "$out/$1.png" ] || return 0
  text=$(mktemp); { node "$root/hub/server/art-cli.js" prompt orcs --draft; printf '\nThat was the people he belongs to. Where the pictures and the text below differ from it, they win.\n\n'; cat "$here/$1.txt"; } > "$text"
  bash "$root/art/concepts/minotaurs/basilisk/vfx/draw.sh" "$text" "$out/$1.png" "${@:2}"; rm -f "$text"
}
one sheet "$art/sheet.png" "$art/in-game.png"
one in-game "$art/in-game.png" "$out/sheet.png"
