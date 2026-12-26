#!/usr/bin/env bash
# Correct single parts of a drawn option with Codex: fix_option.sh <a|b|c> <work folder of the last round> <empty folder> <size> <x> <y> [fix2]
# The tool draws the building too large beside the dwarves. So second.png is the last game picture made smaller (size, 1 for no
# change) on a plain green canvas, with its point x,y (middle of the foot of the hall) where the scale guide has it.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); x=$1 from=$2 work=$3 size=$4 px=$5 py=$6 round=${7:-fix}
mkdir -p "$work"
cp "$from/original.png" "$from/family.png" "$from/guide-game.png" "$work/"
cp "$from/sheet.png" "$work/first.png"
magick -size 1672x941 xc:'#2f3620' \( "$from/in-game.png" -resize "$(python3 -c "print($size * 100)")%" \) \
  -geometry "$(python3 -c "print('%+d%+d' % (821 - $size * $px, 643 - $size * $py))")" -composite "$work/second.png"
python3 -c 'import sys; a, b = (open(p).read() for p in sys.argv[1:]); print(a.replace("@FIX@", b.strip()))' "$here/fix-prompt.txt" "$here/option-$x-$round.txt" > "$work/prompt.txt"
cd "$work"
codex exec --skip-git-repo-check -s workspace-write -C "$work" -i first.png -i second.png -i original.png -i guide-game.png -i family.png - < prompt.txt > log.txt 2>&1
