#!/usr/bin/env bash
# One more picture of one option: finish_option.sh <prompt.txt> <empty work folder> <image>...
# The images are attached in this order under their own names.
set -euo pipefail
prompt=$(realpath "$1") work=$2; shift 2
mkdir -p "$work"; images=()
for f in "$@"; do cp "$f" "$work/"; images+=(-i "$(basename "$f")"); done
cd "$work"
codex exec --skip-git-repo-check -s workspace-write -C "$work" "${images[@]}" - < "$prompt" > log.txt 2>&1
