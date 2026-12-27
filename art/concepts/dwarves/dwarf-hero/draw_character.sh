#!/usr/bin/env bash
# Draw one picture of the final concept with Codex (T567):
#   draw_character.sh <prompt.txt> <empty work folder> <out.png> <reference.png>...
# The references are attached in this order as image 1, 2, ... The parts of the option are added where the prompt says @PARTS@.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); prompt=$(realpath "$1") work=$2 out=$3; shift 3
mkdir -p "$work"; args=(); n=1
for ref in "$@"; do cp "$ref" "$work/image-$n.png"; args+=(-i "image-$n.png"); n=$((n + 1)); done
python3 - "$prompt" "$here/option-a.txt" > "$work/prompt.txt" <<'P'
import re, sys
prompt, option = (open(p).read() for p in sys.argv[1:])
print(prompt.replace("@PARTS@", re.search(r"PARTS:\n(.*?)\nOPTION:", option, re.S)[1]))
P
cd "$work"
codex exec --skip-git-repo-check -s workspace-write -C "$work" "${args[@]}" - < prompt.txt > log.txt 2>&1 || true
[ -f out.png ] || { tail -20 log.txt; exit 1; }
cp out.png "$out"; echo "$out"
