#!/usr/bin/env bash
# Correct both pictures of option A: fix_option.sh <empty work folder> <work folder of A> <work folder of C>
# (work folders of make_option.sh; C lends the build of its wings)
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); work=$1 old=$2
mkdir -p "$work"
cp "$old/sheet.png" "$work/old-sheet.png"; cp "$old/in-game.png" "$work/old-in-game.png"
cp "$old/original.png" "$old/original-game.png" "$work/"; cp "$3/sheet.png" "$work/wing-build.png"
cd "$work"
codex exec --skip-git-repo-check -s workspace-write -C "$work" -i old-sheet.png -i old-in-game.png -i original.png -i original-game.png -i wing-build.png - < "$here/option-a-fix.txt" > log.txt 2>&1
