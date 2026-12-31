#!/usr/bin/env bash
# The solid of a High Elf building in the Hub, for review (the reviewer or the owner approves, never this script):
#   publish.sh <building> <Name> <work dir> <views|stages|models|films> [level …]     (default: level 1); STAGES="2": only that stage
# CROP=<WxH+x+y>: that part of the pictures in the game camera, for a small building.
#   AT1, AT2: the moments of the two stages, when the design has its own (`moments`)
# <work dir>/hub/<solid>/ has the pictures of kit/run.py show, glb/<solid>/ the models, film/<solid>.mp4 the work; <solid> is the id, or id-<level>.
set -euo pipefail
root=$(cd "$(dirname "$0")/../../../.." && pwd); id=$1 name=$2 dir=$3 what=$4; shift 4
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
tool='{"provider":"blender","model":"Blender 5.3 EEVEE (solid of art/models/high-elves/buildings)"}'
# new <stage> <slot> <title> <note> <files…>
new() { local st=$1 sl=$2 title=$3 note=$4 v f; shift 4
  v=$(node "$root/hub/server/art-cli.js" add high-elves "$id" "$st" "$sl" "$1" --author claude --title "$title" --tool "$tool" --note "$note" | grep -o 'v[0-9][0-9][0-9]' | head -1); shift
  for f in "$@"; do node "$root/hub/server/art-cli.js" add high-elves "$id" "$st" "$sl" "$f" --version "$v" >/dev/null; done; echo "$id $st/$sl $v"; }
sides() { mkdir -p "$tmp/$1"; for f in front left back right; do cp "$h/$2body-$f.png" "$tmp/$1/$f.png"; done; }
for l in "${@:-1}"; do
  n=$id$([ "$l" = 1 ] || echo "-$l"); h=$dir/hub/$n; g=$dir/glb/$n
  case $what-$l in
    views-1|stages-1) [ $what = stages ] || { sides b ""; new views body "$name: quatro lados" "Straight on, from one solid; left is the building's own left" "$tmp"/b/{front,left,back,right}.png; }   # stages: the sides of the finished building are approved already
      for s in ${STAGES-1 2}; do p=$([ $s = 1 ] && echo "${AT1-0.3}" || echo "${AT2-0.56}"); t=$([ $s = 1 ] && echo Fundação || echo "Meia obra"); mkdir -p "$tmp/c$s"
        magick \( "$h/at-$p-sheet-front.png" "$h/at-$p-sheet-corner.png" "$h/at-$p-sheet-back.png" -background white -alpha remove -trim +repage -resize 1300x1300 -gravity center -extent 1400x1400 \) +append "$tmp/c$s/sheet.png"; magick "$h/at-$p.png" ${CROP:+-crop "$CROP" +repage} "$tmp/c$s/in-game.png"
        new concept stage-$s "$t" "The work at $p of the way, with scaffold, crane and stock; in-game.png is the camera of the match" "$tmp/c$s/sheet.png" "$tmp/c$s/in-game.png"
        sides s$s "at-$p-"; new views stage-$s "$t: quatro lados" "The same work from its four sides" "$tmp/s$s"/{front,left,back,right}.png; done ;;
    views-*) sides b ""; new views "level-$l" "Nível $l: quatro lados" "Straight on, from one solid; left is the building's own left" "$tmp"/b/{front,left,back,right}.png ;;
    models-1) cp "$g/body.glb" "$tmp/$id-high.glb"; cp "$g/light.glb" "$tmp/$id-light.glb"; cp "$h/front.png" "$tmp/high-game-angle.png"; cp "$h/game.png" "$tmp/light-game-angle.png"; cp "$h/back.png" "$tmp/light-back.png"
      new model body "$name: sólido" "The solid with all its detail. Not from Tripo: no credit spent" "$tmp/high-game-angle.png" "$tmp/$id-high.glb"
      new model light "$name pronto para o jogo" "One picture set for all the buildings of the High Elves" "$tmp/light-game-angle.png" "$tmp/light-back.png" "$tmp/$id-light.glb"
      for s in ${STAGES-1 2}; do p=$([ $s = 1 ] && echo "${AT1-0.3}" || echo "${AT2-0.56}"); cp "$g/stage-$s.glb" "$tmp/$id-stage-$s.glb"; cp "$h/at-$p.png" "$tmp/stage-$s-game-angle.png"
        new model stage-$s "$([ $s = 1 ] && echo Fundação || echo "Meia obra")" "The work of the light model at $p, same picture set" "$tmp/stage-$s-game-angle.png" "$tmp/$id-stage-$s.glb"; done ;;
    models-*) cp "$g/body.glb" "$tmp/$id-level-$l-high.glb"; cp "$g/light.glb" "$tmp/$id-level-$l-light.glb"; cp "$h/front.png" "$tmp/level-$l-high-game-angle.png"; cp "$h/game.png" "$tmp/level-$l-light-game-angle.png"; cp "$h/back.png" "$tmp/level-$l-light-back.png"
      new model "level-$l" "Nível $l: sólido" "What stays from level $((l-1)) is the same piece at the same place. Not from Tripo" "$tmp/level-$l-high-game-angle.png" "$tmp/$id-level-$l-high.glb"
      new model "level-$l-light" "Nível $l pronto para o jogo" "One picture set for all the buildings of the High Elves" "$tmp/level-$l-light-game-angle.png" "$tmp/level-$l-light-back.png" "$tmp/$id-level-$l-light.glb" ;;
    films-1) cp "$dir/film/$n.mp4" "$tmp/construction.mp4"; new animation construction "Construção" "One number drives the work: it stops anywhere and runs backwards (verify_move.py)" "$tmp/construction.mp4" ;;
    films-*) cp "$dir/film/$n.mp4" "$tmp/level-$l-upgrade.mp4"; new animation "level-$l-upgrade" "Subida para o nível $l" "From level $((l-1)): what stays does not move, the rest goes up behind its scaffold" "$tmp/level-$l-upgrade.mp4" ;;
  esac
done
