#!/usr/bin/env bash
# Correct both pictures of one option: fix_option.sh <a|b|c> <empty work folder> <work folder of make_option.sh>
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); x=$1 work=$2 old=$3
mkdir -p "$work"
cp "$old/sheet.png" "$work/old-sheet.png"; cp "$old/in-game.png" "$work/old-in-game.png"
cp "$old"/original{,-weapon}.png "$work/"
magick -background none "$here/emblem.svg" "$work/emblem.png"
cat "$here/fix-prompt.txt" "$here/option-$x-fix.txt" > "$work/prompt.txt"
cd "$work"
codex exec --skip-git-repo-check -s workspace-write -C "$work" -i old-sheet.png -i old-in-game.png -i emblem.png -i original.png -i original-weapon.png - < prompt.txt > log.txt 2>&1
