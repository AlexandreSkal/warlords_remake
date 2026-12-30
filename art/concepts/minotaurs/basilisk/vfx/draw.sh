#!/usr/bin/env bash
# draw.sh <text file> <out.png> <picture> <picture>: one drawing of the effect with Codex ImageGen. Exit 75: image limit.
set -euo pipefail
text=$(realpath "$1") out=$(realpath -m "$2"); shift 2; work=$(mktemp -d "${TMPDIR:-/tmp}/fx-XXXXXX"); trap 'rm -rf "$work"' EXIT; args=(); n=0
for each in "$@"; do n=$((n+1)); magick "$each" -resize 1672x1672 "$work/subject-$n.png"; args+=(-i "subject-$n.png"); done
cd "$work"; timeout 600 codex exec --skip-git-repo-check -s workspace-write -C "$work" "${args[@]}" - < "$text" > log.txt 2>&1 || true
[ ! -s out.png ] || { cp out.png "$out"; echo "$out"; exit 0; }
! grep -q "usage_limit_reached\|hit your usage limit" log.txt || { echo "image limit" >&2; exit 75; }
tail -5 log.txt >&2; exit 1
