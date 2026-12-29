#!/usr/bin/env bash
# Draw the picture of one upgrade again from its WBC2 picture, with Codex ImageGen (T553):
#   draw_upgrade.sh <WBC2 picture> <out.png> "<what it shows>" [owner's note]
# The WBC2 picture comes from `node hub/server/upgrade-cli.js list <race>`. Look at it enlarged
# first: what you write is what keeps small or unclear parts right. Exit code 75: image limit.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
original=$(realpath "$1") out=$(realpath -m "$2") shows=$3 note=${4:-}
work=$(mktemp -d "${TMPDIR:-/tmp}/upgrade-XXXXXX")
trap 'rm -rf "$work"' EXIT
magick "$original" -background '#ff00ff' -flatten -filter Lanczos -resize 768x768 "$work/original.png"
{ cat "$here/upgrade-prompt.txt"; printf '\nWhat it shows: %s\n' "$shows"; [ -z "$note" ] || printf '\nThe owner asks, and this wins over the original: %s\n' "$note"; } > "$work/prompt.txt"
cd "$work"
timeout 600 codex exec --skip-git-repo-check -s workspace-write -C "$work" -i original.png - < prompt.txt > log.txt 2>&1 || true
if [ -s out.png ]; then mkdir -p "$(dirname "$out")"; cp out.png "$out"; exit 0; fi
if grep -q "usage_limit_reached\|hit your usage limit" log.txt; then
  echo "image limit reached, back in $(grep -o 'resets_in_seconds[^0-9]*[0-9]*' log.txt | grep -o '[0-9]*$' | head -1) s" >&2; exit 75
fi
tail -5 log.txt >&2; exit 1
