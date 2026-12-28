#!/usr/bin/env bash
# Draw one card of the style test (T580) with Codex ImageGen: draw.sh <a|b|c> <name> <out folder>
# cards.tsv: name, pictures of the subject (first is the pose), what it shows. Exit 75: image limit.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../../../.." && pwd); style=$1 name=$2; mkdir -p "$3"; out=$(realpath "$3")/$style-$name.png
[ ! -s "$out" ] || exit 0
IFS=$'\t' read -r _ pictures shows < <(grep -P "^$name\t" "$here/cards.tsv")
work=$(mktemp -d "${TMPDIR:-/tmp}/card-XXXXXX"); trap 'rm -rf "$work"' EXIT
args=(); n=0
for each in $pictures; do
  n=$((n+1)); magick "$root/$each" -background '#26221f' -flatten -resize 1024x1024 "$work/subject-$n.png"; args+=(-i "subject-$n.png")
done
anchor=$(grep -oP "^anchor: \K.*" "$here/style-$style.txt" || true)
[ -z "$anchor" ] && anchor_file="" || anchor_file=$([ -e "$root/$anchor" ] && echo "$root/$anchor" || echo "$(dirname "$out")/$anchor")
if [ -n "$anchor_file" ] && [ "$anchor_file" != "$out" ] && [ -e "$anchor_file" ]; then magick "$anchor_file" -resize 1024x1024 "$work/style.png"; args+=(-i style.png); fi
{ cat "$here/prompt.txt"; echo; grep -v '^anchor: ' "$here/style-$style.txt"; printf '\nThe subject: %s\n' "$shows"; } > "$work/prompt.txt"
cd "$work"
timeout 600 codex exec --skip-git-repo-check -s workspace-write -C "$work" "${args[@]}" - < prompt.txt > log.txt 2>&1 || true
[ ! -s out.png ] || { cp out.png "$out"; echo "$out"; exit 0; }
! grep -q usage_limit_reached log.txt || { echo "image limit" >&2; exit 75; }
tail -5 log.txt >&2; exit 1
