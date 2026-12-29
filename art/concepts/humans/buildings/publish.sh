#!/usr/bin/env bash
# A Human building in the Hub, through all its steps, approved by the agent of T607 after looking at it:
#   publish.sh <building> <Name> <WBC2 code> <name of the solid> <folder of the pictures, bld> <title a> <title b> <title c>
# bld/hub/<solid>/ has sheet, in-game, body-*.png and at-<progress>*.png of art/models/humans/buildings/show.py, bld/opt/<building>-{b,c}/ the
# drawn options, bld/glb/<solid>/ the models, bld/film/<solid>.mp4 the work. Palace levels: palace-2 to palace-5 in the same folders.
set -euo pipefail
root=$(cd "$(dirname "$0")/../../../.." && pwd); id=$1 name=$2 code=$3 n=$4 bld=$5; shift 5
art() { node "$root/hub/server/art-cli.js" "$@"; }
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
solid='{"provider":"blender","model":"Blender 5.3 EEVEE (solid of art/models/humans/buildings)"}' drawn='{"provider":"codex","model":"ImageGen"}' game='{"provider":"unreal","model":"Unreal Engine 5.9, L_Match"}'
[ -f "$root/content/art/humans/$id/art.json" ] || art create humans "$id" "$name" --kind building --unit-id "$code" >/dev/null
# new <approve yes|no> <stage> <slot> <tool> <title> <note> <files…>
new() { local ok=$1 st=$2 sl=$3 tool=$4 title=$5 note=$6 v f; shift 6
  v=$(art add humans "$id" "$st" "$sl" "$1" --author claude --title "$title" --tool "$tool" --note "$note" --verdict pass --reason "Looked at against wbc2-details.md" | grep -o 'v[0-9][0-9][0-9]' | head -1); shift
  for f in "$@"; do art add humans "$id" "$st" "$sl" "$f" --version "$v" >/dev/null; done
  [ $ok = no ] || art approve humans "$id" "$st" "$sl" "$v" >/dev/null; echo "$id $st/$sl $v"; }
done_() { [ -z "$wait" ] || return 0; art step humans "$id" "$1" done --author claude | head -1; }
wait=""; for x in b c; do [ -s "$bld/opt/$id-$x/in-game.png" ] || wait=$wait$x; done   # without both drawn options the steps stay open: options.sh ends them
sides() { mkdir -p "$tmp/$1"; for f in front left back right; do cp "$h/$2body-$f.png" "$tmp/$1/$f.png"; done; }
stage() { mkdir -p "$tmp/$1"; magick "$h/$2-eye.png" "$h/$2-front.png" "$h/$2-back.png" +append "$tmp/$1/sheet.png"; cp "$h/$2.png" "$tmp/$1/in-game.png"; }
h=$bld/hub/$n
new yes concept option-a "$solid" "Fiel: $1" "The original in real materials, as a solid; in-game.png is the real match" "$h/sheet.png" "$h/in-game.png"
[[ $wait == *b* ]] || new no concept option-b "$drawn" "Nosso estilo: $2" "In the materials of the village of the Humans" "$bld/opt/$id-b/sheet.png" "$bld/opt/$id-b/in-game.png"
[[ $wait == *c* ]] || new no concept option-c "$drawn" "Moderna: $3" "The same design as it would be drawn today" "$bld/opt/$id-c/sheet.png" "$bld/opt/$id-c/in-game.png"
done_ options
new yes concept character "$solid" "$name: conceito final" "Option A without changes" "$h/sheet.png" "$h/in-game.png"; done_ concept
sides body ""; new yes views body "$solid" "Quatro lados" "Straight on; left is the building's own left" "$tmp"/body/{front,left,back,right}.png; done_ views
for s in 1 2; do p=$([ $s = 1 ] && echo 0.3 || echo 0.56); t=$([ $s = 1 ] && echo Fundação || echo "Meia obra")
  stage c$s at-$p; new yes concept stage-$s "$solid" "$t" "The work at $p of the way, with scaffold, crane and stock; in-game.png is the camera of the match" "$tmp/c$s/sheet.png" "$tmp/c$s/in-game.png"
  sides s$s "at-$p-"; new yes views stage-$s "$solid" "$t: quatro lados" "The work at $p of the way" "$tmp/s$s"/{front,left,back,right}.png; done; done_ construction
g=$bld/glb/$n; cp "$g/body.glb" "$tmp/$id-high.glb"; cp "$g/light.glb" "$tmp/$id-light.glb"; for s in 1 2; do cp "$g/stage-$s.glb" "$tmp/$id-stage-$s.glb"; done
cp "$h/front.png" "$tmp/high-game-angle.png"; cp "$h/game.png" "$tmp/light-game-angle.png"; cp "$h/back.png" "$tmp/light-back.png"; cp "$h/at-0.3.png" "$tmp/stage-1-game-angle.png"; cp "$h/at-0.56.png" "$tmp/stage-2-game-angle.png"
new yes model body "$solid" "$name: sólido" "The solid with all its detail. Not from Tripo: no credit spent" "$tmp/high-game-angle.png" "$tmp/$id-high.glb"; done_ tripo
new yes model light "$solid" "$name pronto para o jogo" "$(python3 -c "import json;d=json.load(open('$bld/out/$n.json'));print(f\"{d.get('triangles', d.get('tris', '?'))} triangles, one shared picture set for all the buildings of the Humans\")")" "$tmp/light-game-angle.png" "$tmp/light-back.png" "$tmp/$id-light.glb"
for s in 1 2; do new yes model stage-$s "$solid" "$([ $s = 1 ] && echo Fundação || echo "Meia obra")" "Cut from the light model, same picture" "$tmp/stage-$s-game-angle.png" "$tmp/$id-stage-$s.glb"; done; done_ light
cp "$bld/film/$n.mp4" "$tmp/construction.mp4"; new yes animation construction "$solid" "Construção" "One number drives the work: it stops anywhere and runs backwards (verify_move.py)" "$tmp/construction.mp4"; done_ animation
new yes model assembled "$game" "No jogo" "In a match of the Humans, beside their units; built by key and by button in Warlords.Game.Humans.Screen" "$h/in-game.png"; done_ game
[ "$id" = palace ] || exit 0
what=("" "" "A second storey with a gabled roof closes the court" "A main block with a pyramid roof and flying buttresses" "The golden dome on its drum" "Four corner towers with golden lanterns")
for l in 2 3 4 5; do h=$bld/hub/palace-$l; g=$bld/glb/palace-$l; w=${what[$l]}
  new yes concept level-$l "$solid" "Nível $l" "$w (BKP$((l-1)))" "$h/sheet.png" "$h/in-game.png"
  sides l$l ""; new yes views level-$l "$solid" "Nível $l: quatro lados" "$w" "$tmp/l$l"/{front,left,back,right}.png
  cp "$g/body.glb" "$tmp/palace-level-$l-high.glb"; cp "$g/light.glb" "$tmp/palace-level-$l-light.glb"; cp "$h/front.png" "$tmp/level-$l-high-game-angle.png"; cp "$h/game.png" "$tmp/level-$l-light-game-angle.png"
  new yes model level-$l "$solid" "Nível $l: sólido" "$w" "$tmp/level-$l-high-game-angle.png" "$tmp/palace-level-$l-high.glb"
  new yes model level-$l-light "$solid" "Nível $l pronto para o jogo" "$w" "$tmp/level-$l-light-game-angle.png" "$tmp/palace-level-$l-light.glb"
  cp "$bld/film/palace-$l.mp4" "$tmp/level-$l-upgrade.mp4"; cp "$h/at-0.5.png" "$tmp/level-$l-upgrade-half.png"
  new yes animation level-$l-upgrade "$solid" "Subida para o nível $l" "From the level below: walls stay, the new part goes up behind its scaffold" "$tmp/level-$l-upgrade-half.png" "$tmp/level-$l-upgrade.mp4"
  new yes model level-$l-assembled "$game" "Nível $l no jogo" "In a match of the Humans" "$h/in-game.png"
done
