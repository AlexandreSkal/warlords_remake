#!/usr/bin/env bash
# Puts the models of T655 in the Hub for review: publish.sh <folder with high/, light/ and renders/>
set -e; export HUB_ART_MEDIA_DIR=${HUB_ART_MEDIA_DIR:-$HOME/Projects/warlords-media}; D=$1; cd "$(dirname "$0")/../../../.."; W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
a(){ node hub/server/art-cli.js add minotaurs "$@" --author claude; }
id(){ grep -oE 'v[0-9]{3}' | head -1; }
views(){ python3 -c "import json,sys; print(json.load(open('content/art/minotaurs/$1/art.json'))['slots']['views/$2']['approved'])"; }
declare -A V
high(){ # unit media-name piece task reason
 local v t='{"provider":"tripo","model":"v3.5-20261108","task":"'$4'"}'; [ -n "$4" ] || t='{"provider":"blender","script":"make_solids.py"}'
 cp $D/renders/$2-$3-sheet.png $W/$3-high-sheet.png; cp $D/high/$2-$3-high.glb $W/$3-high.glb
 v=$(a $1 model $3 $W/$3-high-sheet.png --from views/$3@$(views $1 $3) --tool "$t" --verdict pass --reason "$5" | id); V[$1/$3]=$v
 if [ -f $D/renders/$2-$3-closeups.png ]; then cp $D/renders/$2-$3-closeups.png $W/$3-high-closeups.png; a $1 model $3 $W/$3-high-closeups.png --version $v > /dev/null; fi
 a $1 model $3 $W/$3-high.glb --version $v; }
light(){ # unit media-name reason pieces...
 local u=$1 m=$2 r=$3 from= v p; shift 3; for p in "$@"; do from+=model/$p@${V[$u/$p]},; done; cp $D/renders/$m-light.png $W/light-sheet.png
 v=$(a $u model light $W/light-sheet.png --from ${from%,} --tool '{"provider":"blender","script":"make_light.py"}' --verdict pass --reason "$r" | id)
 for p in "$@"; do a $u model light $D/light/$m/$p-light.glb --version $v; done; }
M="Shape, face, clothes and paint of the approved views; gloss lowered and colours brought back to the views"
high minotaur minotaur body 01a2c4bd-5b39-7058-b58a-4d6f69b05f38 "$M"
high minotaur minotaur flail "" "Measures and paint of the approved views; spikes in even rings"
high minotaur-king king body 01a2c4bd-774c-746e-adea-23f99a5a73b5 "$M"
high minotaur-king king axe 01a2c4c3-28db-7290-9712-67b4c59a5954 "Blade, meander and shaft of the approved views"
high minatour-hero hero body 01a2c4bd-826b-7bdd-90ce-9fdff2c4cc3d "$M"
high minatour-hero hero axe 01a2c4c4-d5b1-798f-9919-7afdbc4d814d "Blade and wrapped shaft of the approved views"
high minatour-hero hero standard 01a2c4c4-e8ff-7012-a36d-87d29be37609 "Head from Tripo, rest of the pole added in Blender (mend.py); bronze put right"
high horned-skull shaman body 01a2c4bd-8e1a-75a8-9c85-938a68e6c0d9 "$M"
high horned-skull shaman staff 01a2c4c4-df47-7b20-99ac-16154bb903fc "Skull, rings and gnarled wood of the approved views"
high basilisk basilisk body 01a2c4c3-085a-74a1-9348-d239f9d98d87 "The approved lizard with horns, stripe and red eyes"
high titan-minotaur titan body 01a2c4c3-13ed-7b10-b9d9-a25f3753ede2 "Tripo made one of the two tall horns; the other is its mirror (mend.py)"
high titan-minotaur titan bearer 01a2c4c3-1f99-75e0-9831-1d0230672cb5 "$M"
high titan-minotaur titan wheel "" "Measures and paint of the approved views"
light minotaur minotaur "5,855 of 6,000 triangles" body flail
light minotaur-king king "5,849 of 6,000 triangles" body axe
light minatour-hero hero "5,869 of 6,000 triangles" body axe standard
light horned-skull shaman "5,848 of 6,000 triangles" body staff
light basilisk basilisk "5,848 of 6,000 triangles" body
light titan-minotaur titan "5,688 of 6,000 triangles with two bearers and four wheels; the ropes are still to come" body bearer wheel
node hub/server/art-cli.js validate
