#!/usr/bin/env bash
# The wall of the High Elves in the Hub, for review (only the owner approves), T704:
#   publish.sh <folder of look_light.py> <views|models|film>
# Pictures: look_light.py -- <light> <folder> elf front,back,left,game 4200 [.30 | .62], card-gate 1600, glb with and without a moment; walls-elf-high.glb and elf-game.png of
# make_high.py and look.py; construction.mp4 of the pictures of `film`.
set -euo pipefail
root=$(cd "$(dirname "$0")/../../../.." && pwd); h=$1 what=$2; tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
tool='{"provider":"blender","model":"Blender 5.3 Cycles (walls of art/models/common/walls, elf.py)"}'
new() { local st=$1 sl=$2 title=$3 note=$4 v f; shift 4                       # <stage> <slot> <title> <note> <files…>
  v=$(node "$root/hub/server/art-cli.js" add high-elves walls "$st" "$sl" "$1" --author claude --title "$title" --tool "$tool" --note "$note" | grep -o 'v[0-9][0-9][0-9]' | head -1); shift
  for f in "$@"; do node "$root/hub/server/art-cli.js" add high-elves walls "$st" "$sl" "$f" --version "$v" >/dev/null; done; echo "$st/$sl $v"; }
flat() { magick "$1" -background '#8a8a8a' -alpha remove -alpha off "${@:3}" "$2"; }
part() { flat "$1" "$2" -gravity west -crop "$(($4 * 100))x1200+$(((21 + $3) * 100 - $4 * 50))+0" +repage; }   # <picture> <out> <middle in metres> <metres wide>; 100 px a metre
for s in 1 2; do
  [ $s = 1 ] && at=30 name=Fundação || { at=62; name="Meia obra"; }; d=$tmp/$s; mkdir "$d"
  case $what in
    views) part "$h/light-elf-front-$at.png" "$d/block-front.png" -18 6; part "$h/light-elf-front-$at.png" "$d/section-front.png" -12 9; part "$h/light-elf-front-$at.png" "$d/gate-front.png" 0 17
      part "$h/light-elf-back-$at.png" "$d/gate-back.png" 0 17; flat "$h/light-elf-left-$at.png" "$d/block-side.png"
      new views stage-$s "$name: lados" "The work of the light pieces at $at of 100, straight on, as the approved views of the finished wall" "$d"/{block-front,section-front,gate-front,gate-back,block-side}.png ;;
    models) flat "$h/light-elf-game-$at.png" "$d/stage-$s-game-angle.png"; cp "$h/walls-elf-stage-$s.glb" "$d/walls-stage-$s.glb"
      new model stage-$s "$name" "The work of the light model at $at of 100, same picture set, with its scaffold" "$d/stage-$s-game-angle.png" "$d/walls-stage-$s.glb" ;;
  esac
done
case $what in
  models) flat "$h/elf-game.png" "$tmp/high-game-angle.png"; cp "$h/walls-elf-high.glb" "$tmp/walls-high.glb"
    new model body "Muralha dos Altos Elfos: sólido" "The pieces with all their detail, by script. Not from Tripo: no credit spent" "$tmp/high-game-angle.png" "$tmp/walls-high.glb"
    flat "$h/light-elf-game.png" "$tmp/light-game-angle.png"; flat "$h/light-elf-card-gate.png" "$tmp/light-gate.png"; cp "$h/walls-elf-light.glb" "$tmp/walls-light.glb"
    new model light "Muralha pronta para o jogo" "Block with doors, wall with walkway, steps up to each block and gate, on the grid of the wall of the Dwarves, one picture set of 4096" "$tmp/light-game-angle.png" "$tmp/light-gate.png" "$tmp/walls-light.glb" ;;
  film) cp "$h/construction.mp4" "$tmp/"; new animation construction "Construção" "One number drives the work: it stops anywhere and runs backwards" "$tmp/construction.mp4" ;;
esac
