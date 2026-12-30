#!/usr/bin/env bash
# A portrait of the Human Hero with Codex ImageGen (T607): draw.sh <letter of faces.tsv> <out folder>. Exit 75: image limit.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../../../.." && pwd); x=$1; mkdir -p "$2"; out=$(realpath "$2")/portrait-$x.png
[ ! -s "$out" ] || exit 0
IFS=$'\t' read -r _ _ who < <(grep -P "^$x\t" "$here/faces.tsv")
work=$(mktemp -d "${TMPDIR:-/tmp}/portrait-XXXXXX"); trap 'rm -rf "$work"' EXIT
cp "$root/content/art/humans/human-hero/concept/character/v001/character-front.png" "$work/body.png"
cp "$root/content/art/dwarves/hero-portraits/concept/option-i/v002/portrait.png" "$work/style.png"
race=$(node -e 'const s=JSON.parse(require("fs").readFileSync(process.argv[1]));console.log(s.face.filter(e=>e.name!=="Women").map(e=>e.name+": "+e.value).join(". "))' "$root/content/art/humans/style.json")
p=$(cat "$here/prompt.txt"); p=${p/@RACE@/"$race"}; p=${p/@WHO@/"$who"}; printf '%s\n' "$p" > "$work/prompt.txt"
cd "$work"
timeout 900 codex exec --skip-git-repo-check -s workspace-write -C "$work" -i body.png -i style.png - < prompt.txt > log.txt 2>&1 || true
[ ! -s out.png ] || { cp out.png "$out"; echo "$out"; exit 0; }
! grep -q "usage_limit_reached\|hit your usage limit" log.txt || { echo "image limit" >&2; exit 75; }
tail -5 log.txt >&2; exit 1
