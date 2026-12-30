#!/usr/bin/env bash
# Correct the pictures of one option: fix_option.sh <a|b|c> <empty work folder> <folder with old sheet.png and in-game.png> <guide folder> <folder of make_original.py>
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../../../.." && pwd); x=$1 work=$2 old=$3
mkdir -p "$work"; cp "$old/sheet.png" "$work/old-sheet.png"; cp "$old/in-game.png" "$work/old-in-game.png"; cp "$4/guide-sheet.png" "$4/guide-game.png" "$5/original-game.png" "$work/"
cp "$root/content/art/orcs/orc/concept/character/v001/in-game.png" "$work/orc-game.png"
cat "$here/fix-prompt.txt" "$here/option-$x-fix.txt" > "$work/prompt.txt"; cd "$work"
codex exec --skip-git-repo-check -s workspace-write -C "$work" -i old-sheet.png -i old-in-game.png -i guide-sheet.png -i guide-game.png -i original-game.png -i orc-game.png - < prompt.txt > log.txt 2>&1
