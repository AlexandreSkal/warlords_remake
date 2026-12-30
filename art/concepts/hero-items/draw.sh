#!/usr/bin/env bash
# Draw one item of items.tsv with Codex ImageGen: draw.sh <id> <out folder>. Exit 75: image limit. An existing picture is kept.
# All of them, eight at a time: cut -f1 items.tsv | xargs -P 8 -I{} ./draw.sh {} <out folder>
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); id=$1; mkdir -p "$2"; out=$(realpath "$2")/$id.png
[ ! -s "$out" ] || exit 0
IFS=$'\t' read -r _ slot name _ < <(grep -P "^$id\t" "$here/items.tsv")
work=$(mktemp -d "${TMPDIR:-/tmp}/item-XXXXXX"); trap 'rm -rf "$work"' EXIT
{ cat "$here/style.txt"; printf '\nView: %s\n\nThe item: %s. %s\n' "$(grep -P "^$slot\t" "$here/kinds.tsv" | cut -f2)" "$name" "$(grep -P "^$id\t" "$here/items.tsv" | cut -f7)"; } > "$work/prompt.txt"
cd "$work"
timeout 900 codex exec --skip-git-repo-check -s workspace-write -C "$work" - < prompt.txt > log.txt 2>&1 || true
[ ! -s out.png ] || { cp out.png "$out"; echo "$id"; exit 0; }
! grep -q "usage_limit_reached\|hit your usage limit" log.txt || { echo "$id: image limit" >&2; exit 75; }
echo "$id: failed" >&2; tail -5 log.txt >&2; exit 1
