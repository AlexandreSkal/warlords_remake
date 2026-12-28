#!/usr/bin/env bash
# The final concept of a hero body with Codex (T597): draw.sh <unit> <letter of its option> <work folder>
# Front and weapon together, then back and battle; an existing picture is kept. Then finish_character.py for the figures.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../../../../.." && pwd); unit=$1 x=$2; mkdir -p "$3/$unit"; w=$(realpath "$3/$unit")
hero=$root/content/art/dwarves/dwarf-hero/concept/character/v001; parts=$root/art/concepts/dwarves/$unit/parts.txt
sheet=$root/content/art/dwarves/hero-bodies/concept/option-$x/v001/sheet.png
magick "$sheet" -crop 3x1@ +repage -resize 200% "$w/view-%d.png"
draw() { # <prompt> <references>...
  local name=$1 dir=$w/$1; shift; [ ! -s "$w/$name.png" ] || return 0
  mkdir -p "$dir"; local args=() n=1 ref prompt; for ref in "$@"; do cp "$ref" "$dir/image-$n.png"; args+=(-i "image-$n.png"); n=$((n+1)); done
  prompt=$(cat "$here/$name.txt"); prompt=${prompt/@PARTS@/"$(sed -n 's/^PARTS: //p' "$parts")"}; prompt=${prompt/@WEAPON@/"$(sed -n 's/^WEAPON: //p' "$parts")"}
  printf '%s\n' "$prompt" > "$dir/prompt.txt"
  (cd "$dir"; timeout 900 codex exec --skip-git-repo-check -s workspace-write -C "$dir" "${args[@]}" - < prompt.txt > log.txt 2>&1) || true
  [ -s "$dir/out.png" ] || { tail -5 "$dir/log.txt" >&2; return 1; }
  cp "$dir/out.png" "$w/$name.png"; echo "$w/$name.png"
}
draw front "$w/view-0.png" "$w/view-2.png" "$hero/character-front.png" & a=$!
draw weapon "$w/view-0.png" & b=$!
wait $a; wait $b
draw back "$w/front.png" "$w/view-1.png" & a=$!
draw battle "$hero/in-game.png" "$w/front.png" "$w/weapon.png" & b=$!
wait $a; wait $b
