#!/usr/bin/env bash
# Correct both pictures of one option: fix_option.sh <a|b|c> <empty work folder> <work folder of make_option.sh> [battle picture whose wings are right]
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); x=$1 work=$2 old=$3
mkdir -p "$work"
cp "$old/sheet.png" "$work/old-sheet.png"; cp "$old/in-game.png" "$work/old-in-game.png"
cp "$old/original.png" "$old/original-game.png" "$old/original-head.png" "$old/guide-sheet.png" "$old/guide-game.png" "$work/"
images=(-i old-sheet.png -i old-in-game.png -i original.png -i original-game.png -i original-head.png -i guide-sheet.png -i guide-game.png)
if [ -n "${4:-}" ]; then cp "$4" "$work/pose.png"; images+=(-i pose.png); fi
cat "$here/fix-prompt.txt" "$here/option-$x-fix.txt" > "$work/prompt.txt"
cd "$work"
codex exec --skip-git-repo-check -s workspace-write -C "$work" "${images[@]}" - < prompt.txt > log.txt 2>&1
