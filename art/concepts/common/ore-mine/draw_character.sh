#!/usr/bin/env bash
# Draw the final concept from option A with Codex (T343): draw_character.sh <empty work folder> <output folder of make_original.py>
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../../../.." && pwd); work=$1
mkdir -p "$work"
cp "$root/content/art/common/ore-mine/concept/option-a/v001/sheet.png" "$work/option-sheet.png"
cp "$here/scale/guide-game.png" "$2/original.png" "$work/"
cp "$root/content/art/dwarves/dwarf-infantry/concept/character/v005/in-game.png" "$work/infantry.png"
cp "$root/content/art/common/gold-mine/concept/character/v001/sheet.png" "$work/gold-mine.png"
cd "$work"
codex exec --skip-git-repo-check -s workspace-write -C "$work" -i option-sheet.png -i guide-game.png -i original.png -i infantry.png -i gold-mine.png - < "$here/character-prompt.txt" > log.txt 2>&1
