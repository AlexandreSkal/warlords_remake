#!/usr/bin/env bash
# Proofs of the base prompt of a race (T602): draw.sh <race> <man|woman|elder|body> <board.png> <work folder>. Exit 75: image limit.
# Only the prompt and a sheet of the board go in, so the owner sees what the text itself gives. add.py puts them on the page.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../../../.." && pwd); race=$1 kind=$2 dir=$(realpath -m "$4")/$2; mkdir -p "$dir"; cp "$3" "$dir/board.png"; rm -f "$dir/out.png"
IFS=$'\t' read -r _ _ who < <(grep -P "^$kind\t" "$here/proofs.tsv")
{ echo "Use your image generation tool to make ONE square picture, 1024 x 1024, and save it in this folder as out.png. Do nothing else."
  node "$root/hub/server/art-cli.js" prompt "$race" --draft
  echo "THIS PICTURE: $who Plain dark grey background, soft daylight from one side. Rich realistic oil painting."
  echo "board.png shows where the look comes from. Take the people from it, never copy one of its pictures, faces or poses."; } > "$dir/prompt.txt"
(cd "$dir"; timeout 900 codex exec --skip-git-repo-check -s workspace-write -C "$dir" -i board.png - < prompt.txt > log.txt 2>&1) || true
[ ! -s "$dir/out.png" ] || { echo "$dir/out.png"; exit 0; }
! grep -q usage_limit_reached "$dir/log.txt" || { echo "image limit" >&2; exit 75; }
tail -5 "$dir/log.txt" >&2; exit 1
