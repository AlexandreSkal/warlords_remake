#!/usr/bin/env bash
# Draw the final concept from option A (VA02) with Codex (T340): draw.sh <empty work folder>
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../../../../.." && pwd); work=$1
mkdir -p "$work"
cp "$root/content/art/dwarves/tower-dwarf/concept/option-a/v002/sheet.png" "$work/option-sheet.png"
cp "$here/../scale/guide-sheet.png" "$here/../scale/guide-game.png" "$work/"
cp "$root/content/art/dwarves/citadel/concept/character/v001/sheet.png" "$work/citadel.png"
cp "$root/content/art/dwarves/dwarf-infantry/concept/character/v005/in-game.png" "$work/infantry.png"
cd "$work"
codex exec --skip-git-repo-check -s workspace-write -C "$work" -i option-sheet.png -i guide-sheet.png -i guide-game.png -i citadel.png -i infantry.png - < "$here/prompt.txt" > log.txt 2>&1
