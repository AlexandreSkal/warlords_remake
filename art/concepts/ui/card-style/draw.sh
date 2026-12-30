#!/usr/bin/env bash
# Draw one card of the style test (T580) with Codex ImageGen: draw.sh <a|b|c|d> <name> <out folder>
# BASE=<race>: the base prompt of that race stands before the rest, for a person of it (T669).
# cards.tsv: name, pictures of the subject (first is the pose), what it shows. Exit 75: image limit.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../../../.." && pwd); style=$1 name=$2; mkdir -p "$3"; out=$(realpath "$3")/$style-$name.png
[ ! -s "$out" ] || exit 0
IFS=$'\t' read -r _ pictures shows < <(grep -P "^$name\t" "$here/cards.tsv")
work=$(mktemp -d "${TMPDIR:-/tmp}/card-XXXXXX"); trap 'rm -rf "$work"' EXIT
args=(); n=0
for each in $pictures; do
  file=$root/$each
  # "wbc2:BKP0" is the building of the old game: view, outline and parts come from it (T642).
  [[ $each != wbc2:* ]] || file=${HUB_REFERENCE_DIR:-$root/reverse-engineering/extracted}/icons/buildings/${each#wbc2:}.png
  n=$((n+1)); magick "$file" -background '#26221f' -flatten -resize 1024x1024 "$work/subject-$n.png"; args+=(-i "subject-$n.png")
done
# "anchor:" of the style names finished cards of the set, in the repository or in the folder of the drawings.
n=0
for anchor in $(grep -oP "^anchor: \K.*" "$here/style-$style.txt" || true); do
  [ -e "$root/$anchor" ] && file=$root/$anchor || file=$(dirname "$out")/$anchor
  if [ "$file" != "$out" ] && [ -e "$file" ]; then n=$((n+1)); magick "$file" -resize 1024x1024 "$work/style-$n.png"; args+=(-i "style-$n.png"); fi
done
# Style d: the place behind belongs to the class (classes.tsv); a finished card of that class shows it.
place=""
if [ "$style" = d ]; then
  IFS=$'\t' read -r _ class spot same < <(grep -P "^$name\t" "$here/scenes.tsv")
  place="The place behind, the same for every card of this class: $(grep -P "^$class\t" "$here/classes.tsv" | cut -f2) Here: $spot"
  if [ -n "$same" ] && [ -e "$(dirname "$out")/$same" ]; then magick "$(dirname "$out")/$same" "$work/class.png"; args+=(-i class.png); place+=" class.png is a finished card of this class: the same place, stone, light and colours behind, seen from another spot; never its subject."; fi
fi
base() {
  [ -n "${BASE:-}" ] || return 0
  node "$root/hub/server/art-cli.js" prompt "$BASE" --draft
  printf '\nThat was the people the subject belongs to. Where the pictures of the subject and the text below differ from it, they win: its own body, clothes and feet, and a painting, no photograph.\n\n'
}
base > "$work/base.txt"
{ cat "$work/base.txt" "$here/prompt.txt"; echo; grep -v '^anchor: ' "$here/style-$style.txt"; printf '\nThe subject: %s\n%s\n' "$shows" "$place"; } > "$work/prompt.txt"
cd "$work"
timeout 600 codex exec --skip-git-repo-check -s workspace-write -C "$work" "${args[@]}" - < prompt.txt > log.txt 2>&1 || true
[ ! -s out.png ] || { cp out.png "$out"; echo "$out"; exit 0; }
! grep -q "usage_limit_reached\|hit your usage limit" log.txt || { echo "image limit" >&2; exit 75; }
tail -5 log.txt >&2; exit 1
