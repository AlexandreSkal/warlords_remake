#!/usr/bin/env bash
# The four sides of a hero body in T-pose with Codex (T599): draw.sh <unit> <work folder> [<side>...]
# The front comes first, the others are drawn from it at the same time. An existing picture is kept.
# A body without a RIGHT line in parts.txt is the same on both sides: finish.py mirrors the left.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../../../../.." && pwd); unit=$1; mkdir -p "$2/$unit"; w=$(realpath "$2/$unit")
c=$root/content/art/dwarves/$unit/concept/character/v001; pose=$root/content/art/dwarves/dwarf-hero/views/body/v001; parts=$root/art/concepts/dwarves/$unit/parts.txt
line() { sed -n "s/^$1: //p" "$parts"; }
draw() { # <side> <references>
  local side=$1 dir=$w/$1 args=() n=1 ref p; shift; [ ! -s "$w/$side.png" ] || return 0
  mkdir -p "$dir"; rm -f "$dir/out.png"; for ref in "$@"; do cp "$ref" "$dir/image-$n.png"; args+=(-i "image-$n.png"); n=$((n+1)); done
  p=$(cat "$here/$side.txt"); p=${p/@PARTS@/"$(line PARTS)"}; p=${p/@POSE@/"$(line POSE)"}; p=${p/@SIDE@/"$(line "${side^^}")"}; printf '%s\n' "$p" > "$dir/prompt.txt"
  (cd "$dir"; timeout 900 codex exec --skip-git-repo-check -s workspace-write -C "$dir" "${args[@]}" - < prompt.txt > log.txt 2>&1) || true
  [ -s "$dir/out.png" ] || { tail -5 "$dir/log.txt" >&2; return 1; }
  cp "$dir/out.png" "$w/$side.png"; echo "$w/$side.png"
}
draw front "$c/character-front.png" "$c/character-back.png" "$pose/front.png"
for side in back left right; do [ -z "$(line ${side^^})" ] || draw $side "$w/front.png" "$c/character-back.png" "$pose/$side.png" & done; wait
