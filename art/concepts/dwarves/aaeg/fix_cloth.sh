#!/usr/bin/env bash
# Battle of option B: put the cloth on the back of the gliding eagle, on an enlarged part of the
# picture, and paste it back: fix_cloth.sh <empty work folder> <in-game.png before> <corrected sheet.png>
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); work=$1
mkdir -p "$work"
cp "$3" "$work/sheet.png"
magick "$2" -crop 480x270+590+215 +repage -resize 1672x941! "$work/crop.png"
(cd "$work" && codex exec --skip-git-repo-check -s workspace-write -C "$work" -i crop.png -i sheet.png - < "$here/option-b-cloth-fix.txt" > log.txt 2>&1)
magick "$work/new.png" -resize 480x270! "$work/small.png"
magick -size 480x270 xc:black -fill white -draw "roundrectangle 14,14 465,255 20,20" -blur 0x6 "$work/mask.png"
magick "$2" \( "$work/small.png" "$work/mask.png" -alpha off -compose CopyOpacity -composite \) -geometry +590+215 -compose Over -composite "$work/in-game.png"
