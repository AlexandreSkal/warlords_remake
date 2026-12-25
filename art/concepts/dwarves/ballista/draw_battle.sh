#!/usr/bin/env bash
# Draw in-game.png of the final concept with Codex: draw_battle.sh <empty work folder>
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../../../.." && pwd); work=$1
option="$root/content/art/dwarves/ballista/concept/option-a/v001"
mkdir -p "$work"
magick "$option/in-game.png" -crop 1100x941+572+0 +repage "$work/option-in-game.png"  # without the skeletons
cp "$option/sheet.png" "$work/option-sheet.png"
cp "$here/scale/guide-game.png" "$here/scale/guide-sheet.png" "$work/"
cd "$work"
codex exec --skip-git-repo-check -s workspace-write -C "$work" -i option-in-game.png -i guide-game.png -i option-sheet.png -i guide-sheet.png - < "$here/character-battle-prompt.txt" > log.txt 2>&1
