#!/usr/bin/env bash
# Correct both pictures of one option: fix_option.sh <a|b|c> <empty work folder> <output folder of make_original.py> [version, v001]
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../../../.." && pwd); x=$1 work=$2
old=$root/content/art/common/crystal-mine/concept/option-$x/${4:-v001}
mkdir -p "$work"
cp "$old/sheet.png" "$work/old-sheet.png"; cp "$old/in-game.png" "$work/old-in-game.png"
cp "$3/original.png" "$3/original-game.png" "$work/"
cd "$work"
codex exec --skip-git-repo-check -s workspace-write -C "$work" -i old-sheet.png -i old-in-game.png -i original.png -i original-game.png - < "$here/option-$x-fix.txt" > log.txt 2>&1
