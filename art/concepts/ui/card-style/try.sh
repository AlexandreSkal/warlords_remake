#!/usr/bin/env bash
# Put one set of the style test (T580) on the cards and take pictures of the match: try.sh <now|a|b|c|d> <folder of the drawings>
# It changes content/ui/pictures of this checkout and puts it back: only in a worktree, with Content and Binaries copied in.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../../../.." && pwd); set=$1 from=$(realpath "$2"); to=$root/content/ui/pictures
[ -f "$root/.git" ] || { echo "only in a worktree" >&2; exit 1; }
trap 'git -C "$root" checkout -q -- content/ui/pictures; rm -f "$to/titan-dwarf.png"' EXIT
number() { magick "$1" -resize 256x256 -fill '#120d08c7' -stroke '#f3e3b4' -strokewidth 4.6 -draw 'circle 41,41 41,8' \
  -stroke none -fill '#fff6dc' -font "$root/content/ui/fonts/WarlordsSC-Bold.ttf" -pointsize 52 -gravity center -annotate -87-86 "$2" "$3"; }
if [ "$set" = c ]; then
  number "$to/citadel.png" 2 "$to/dwarves/citadel-level-2.png"; number "$from/c-messenger-cut.png" 1 "$to/dwarves/palace-messenger.png"; cp "$from/c-titan.png" "$to/titan-dwarf.png"
elif [ "$set" != now ]; then
  if [ "$set" != d ]; then # d goes with the upgrades as they are
    number "$from/$set-level.png" 2 "$to/dwarves/citadel-level-2.png"; number "$from/$set-messenger.png" 1 "$to/dwarves/palace-messenger.png"
  fi
  magick "$from/$set-titan.png" -resize 256x256 "$to/titan-dwarf.png"
  for n in lord runner infantry crossbow berserker; do magick "$from/$set-$n.png" -resize 256x256 "$to/dwarf-$n.png"; done
fi
# Now and then the place where the match begins is another one and the click misses the building: again, then.
for try in 1 2 3; do
  HUD_STEPS=$here/steps.txt HUD_TIMEOUT=60 UE_LOG=$from/$set.log "$root/unreal/scripts/check_hud.sh" "$from/$set" && exit 0
done
exit 1
