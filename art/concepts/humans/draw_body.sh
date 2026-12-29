#!/usr/bin/env bash
# Front, T-pose, left side and back of a human unit with Codex (T607): draw_body.sh <unit> <sheet.png of the chosen option> <work folder>
# An existing picture is kept, so a run can go on. Exit 75: image limit. Right side: the left one mirrored, unless the unit has a one-sided part.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../../.." && pwd); unit=$1; mkdir -p "$3/$unit"; w=$(realpath "$3/$unit")
p=$root/content/art/humans/peasant
magick "$2" -crop 3x1@ +repage -resize 200% "$w/view-%d.png"
draw() { # <name> <references>...
  local name=$1 dir=$w/$1; shift; [ ! -s "$w/$name.png" ] || return 0
  mkdir -p "$dir"; rm -f "$dir/out.png"; local args=() n=1 ref; for ref in "$@"; do cp "$ref" "$dir/image-$n.png"; args+=(-i "image-$n.png"); n=$((n+1)); done
  python3 - "$here/$name.txt" "$here/$unit/parts.txt" > "$dir/prompt.txt" <<'P'
import sys
text = open(sys.argv[1]).read(); parts = dict(line.rstrip("\n").split(": ", 1) for line in open(sys.argv[2]) if ": " in line)
for key in ("SUBJECT", "PARTS", "GEAR", "LEAVE"): text = text.replace("@" + key + "@", parts.get(key, ""))
print(text)
P
  (cd "$dir"; timeout 900 codex exec --skip-git-repo-check -s workspace-write -C "$dir" "${args[@]}" - < prompt.txt > log.txt 2>&1) || true
  [ -s "$dir/out.png" ] || { grep -q "usage_limit_reached\|hit your usage limit" "$dir/log.txt" && { echo "image limit" >&2; exit 75; }; tail -5 "$dir/log.txt" >&2; return 1; }
  cp "$dir/out.png" "$w/$name.png"; echo "$w/$name.png"
}
draw front "$w/view-0.png" "$w/view-1.png" "$p/concept/character/v001/character-front.png"
draw tpose "$w/front.png" "$p/concept/body/v001/body-tpose-front.png"
draw side "$w/tpose.png" "$p/views/body/v001/left.png" & a=$!
draw back "$w/tpose.png" "$p/views/body/v001/back.png" "$w/view-2.png" & b=$!
wait $a; wait $b
