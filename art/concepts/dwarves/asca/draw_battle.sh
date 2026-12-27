#!/usr/bin/env bash
# Draw in-game.png of the final concept with Codex: draw_battle.sh <folder with corner.png and front.png on white> <empty work folder>
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../../../.." && pwd); work=$2
mkdir -p "$work"
cp "$root/content/art/dwarves/asca/concept/option-a/v001/in-game.png" "$work/option-in-game.png"
cp "$1/corner.png" "$1/front.png" "$work/"
cd "$work"
codex exec --skip-git-repo-check -s workspace-write -C "$work" -i option-in-game.png -i corner.png -i front.png - < "$here/character-battle-prompt.txt" > log.txt 2>&1
