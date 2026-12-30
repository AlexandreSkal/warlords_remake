#!/usr/bin/env bash
# The Bone Walls in the Hub, for review (the reviewer or the owner approves, never this script), T692:
#   publish.sh <folder of look_light.py> <stages|models|film>        models also wants light-gate.png (views gate:shut-25 and gate:shut155), and HIGH=<folder of make_high.py> with the picture of look.py in it, or it leaves the detailed model out
# STAGES=2: only that one. Pictures: look_light.py <light> <folder> bone sheet:-45,sheet:0,sheet:135,yard:-25 2000 <moment>, and sides 5600 <moment>.
set -euo pipefail
root=$(cd "$(dirname "$0")/../../../.." && pwd); h=$1 what=$2; tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
tool='{"provider":"blender","model":"Blender 5.3 Cycles (walls of art/models/common/walls, bone.py)"}'
new() { local st=$1 sl=$2 title=$3 note=$4 v f; shift 4                       # <stage> <slot> <title> <note> <files…>
  v=$(node "$root/hub/server/art-cli.js" add orcs bone-walls "$st" "$sl" "$1" --author claude --title "$title" --tool "$tool" --note "$note" | grep -o 'v[0-9][0-9][0-9]' | head -1); shift
  for f in "$@"; do node "$root/hub/server/art-cli.js" add orcs bone-walls "$st" "$sl" "$f" --version "$v" >/dev/null; done; echo "$st/$sl $v"; }
flat() { magick "$1" -background '#8a8a8a' -alpha remove -alpha off "${@:3}" "$2"; }
for s in ${STAGES-1 2}; do
  [ "$s" = 1 ] && at=${AT1-30} name=Fundação || { at=${AT2-59}; name="Meia obra"; }; d=$tmp/$s; mkdir "$d"
  case $what in
    stages)
      magick "$h/light-bone-sheet_-45-$at.png" "$h/light-bone-sheet_0-$at.png" "$h/light-bone-sheet_135-$at.png" -background '#8a8a8a' -alpha remove -alpha off -append "$d/sheet.png"
      cp "$h/light-bone-yard_-25-$at.png" "$d/in-game.png"
      new concept stage-$s "$name" "The work at $at of 100: block, wall and both joined, from three directions; in-game.png is the camera of the match" "$d/sheet.png" "$d/in-game.png"
      i=0; for f in block-front:-10.2 wall-front:-3.2 wall-end:3.4 block-side:10.2; do                # 200 px a metre, the picture is 28 m wide
        flat "$h/light-bone-sides-$at.png" "$d/${f%:*}.png" -gravity west -crop "1400x1600+$(awk "BEGIN{print int((14+${f#*:})*200-700)}")+0" +repage; done
      new views stage-$s "$name: quatro lados" "The same work straight on, as in the approved views of the finished wall" "$d"/{block-front,wall-front,wall-end,block-side}.png ;;
    models)
      cp "$h/light-bone-yard_-25-$at.png" "$d/stage-$s-game-angle.png"; cp "$h/walls-bone-stage-$s.glb" "$d/bone-walls-stage-$s.glb"
      new model stage-$s "$name" "The work of the light model at $at of 100, same picture set, with its scaffold" "$d/stage-$s-game-angle.png" "$d/bone-walls-stage-$s.glb" ;;
  esac
done
case $what in
  models)
   if [ -n "${HIGH:-}" ]; then flat "$HIGH/bone-sheet_-45.png" "$tmp/high-sheet.png"; cp "$HIGH/walls-bone-high.glb" "$tmp/bone-walls-high.glb"
    new model body "Muro de ossos: sólido" "The pieces with all their detail, by script. Not from Tripo: no credit spent; the skull is the one of the Totem" "$tmp/high-sheet.png" "$tmp/bone-walls-high.glb"; fi
    cp "$h/light-bone-yard_-25.png" "$tmp/light-game-angle.png"; flat "$h/light-bone-sheet_-45.png" "$tmp/light-sheet.png"; cp "$h/light-gate.png" "$tmp/"; cp "$h/walls-bone-light.glb" "$tmp/bone-walls-light.glb"
    new model light "Muro de ossos pronto para o jogo" "${NOTE:-Block, wall and gate with one picture set of 4096; the aslant wall is a file of its own and not in this line}" "$tmp/light-game-angle.png" "$tmp/light-sheet.png" "$tmp/light-gate.png" "$tmp/bone-walls-light.glb" ;;
  film) cp "$h/construction.mp4" "$tmp/"; new animation construction "Construção" "One number drives the work: it stops anywhere and runs backwards" "$tmp/construction.mp4" ;;
esac
