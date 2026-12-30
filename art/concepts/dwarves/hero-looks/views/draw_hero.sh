#!/usr/bin/env bash
# The front of a hero body on the proportions of the Dwarf Hero in the game (T700):
#   draw_hero.sh <unit> <face: name of a line in faces-hero.tsv> <out.png>
# Replaces draw_dwarf.sh, whose "five heads tall" gave big heads, short legs and ugly faces.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../../../../.." && pwd); unit=$1; out=$(realpath -m "$3"); dir=${out%.png}; mkdir -p "$dir"
line() { sed -n "s/^$1: //p" "$root/art/concepts/dwarves/$unit/parts.txt"; }
face=$(awk -F'\t' -v f="$2" '$1 == f { print $2 }' "$here/faces-hero.tsv"); [ -n "$face" ] || { echo "no face $2" >&2; exit 1; }
cp "$root/content/art/dwarves/dwarf-hero/views/body/v001/front.png" "$dir/image-1.png"
cp "$root/content/art/dwarves/$unit/concept/character/v001/character-front.png" "$dir/image-2.png"
p=$(cat "$here/front-hero.txt"); p=${p/@FACE@/"$face"}; p=${p/@PARTS@/"$(line PARTS)"}; p=${p/@POSE@/"$(line POSE)"}; printf '%s\n' "$p" > "$dir/prompt.txt"
rm -f "$dir/out.png"
(cd "$dir"; timeout 540 codex exec --skip-git-repo-check -s workspace-write -C "$dir" -i image-1.png -i image-2.png - < prompt.txt > log.txt 2>&1) || true
[ -s "$dir/out.png" ] || { tail -5 "$dir/log.txt" >&2; exit 1; }
cp "$dir/out.png" "$out"; echo "$out"
