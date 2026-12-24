#!/usr/bin/env bash
# One picture with Codex ImageGen (T298): run_image.sh PROMPT.txt OUT.png REF.png [REF.png ...]
# Works in a fresh scratch folder, so Codex sees only the prompt and the references.
set -euo pipefail
prompt=$(realpath "$1"); out=$(realpath -m "$2"); shift 2
work=$(mktemp -d "${TMPDIR:-/tmp}/daemon-image.XXXXXX"); args=(); n=1
for ref in "$@"; do cp "$ref" "$work/image$n.png"; args+=(-i "image$n.png"); n=$((n + 1)); done
{
  echo "Use the built-in image generation tool with the attached images as references, in the order attached (image 1 first). Make ONE square picture, save it in the current folder as out.png, and stop. Do not draw it with code. One picture only, no second version. If the tool refuses because of a usage limit, say so with the exact reset time and stop."
  echo; cat "$prompt"
} > "$work/prompt.txt"
cd "$work"
codex exec --skip-git-repo-check -s workspace-write -C "$work" "${args[@]}" - < prompt.txt > log.txt 2>&1 || true
[ -f out.png ] || { tail -20 log.txt; exit 1; }
mkdir -p "$(dirname "$out")"; cp out.png "$out"; echo "$out"
