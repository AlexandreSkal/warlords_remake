#!/usr/bin/env bash
# The front of a hero body with dwarf proportions (T600): draw_dwarf.sh <unit> <guide.png from stocky.py> <portrait.png> <out.png>
# The other sides then come from draw.sh, with this picture as front.png in its work folder.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../../../../.." && pwd); unit=$1; out=$(realpath -m "$4"); dir=${out%.png}; mkdir -p "$dir"
line() { sed -n "s/^$1: //p" "$root/art/concepts/dwarves/$unit/parts.txt"; }
cp "$2" "$dir/image-1.png"; cp "$root/content/art/dwarves/$unit/concept/character/v001/character-front.png" "$dir/image-2.png"; cp "$3" "$dir/image-3.png"
p=$(cat "$here/front-dwarf.txt"); for k in FACE PARTS POSE; do p=${p/@$k@/"$(line $k)"}; done; printf '%s\n' "$p" > "$dir/prompt.txt"
(cd "$dir"; timeout 900 codex exec --skip-git-repo-check -s workspace-write -C "$dir" -i image-1.png -i image-2.png -i image-3.png - < prompt.txt > log.txt 2>&1) || true
[ -s "$dir/out.png" ] || { tail -5 "$dir/log.txt" >&2; exit 1; }
cp "$dir/out.png" "$out"; echo "$out"
