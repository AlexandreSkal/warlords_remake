#!/usr/bin/env bash
# Final concept (T570): make_final.sh <empty work folder>
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); work=$1; art=$here/../../../../content/art/common/walls/concept/character
mkdir -p "$work"; cp "$here"/scale/guide-{manned,manned-sheet,slots}.png "$work/"
cp "$art/v002/in-game.png" "$work/chosen.png"; cp "$art/v001/in-game.png" "$work/steps.png"
python3 "$here/final-prompt.py" > "$work/prompt.txt"
cd "$work"
codex exec --skip-git-repo-check -s workspace-write -C "$work" -i guide-manned.png -i guide-manned-sheet.png -i chosen.png -i steps.png -i guide-slots.png - < prompt.txt > log.txt 2>&1
