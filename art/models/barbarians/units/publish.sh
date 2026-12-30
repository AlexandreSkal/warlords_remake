#!/usr/bin/env bash
# Puts the models of T635 in the Hub for review: publish.sh <folder with high/, light/ and renders/>
set -e; export HUB_ART_MEDIA_DIR=${HUB_ART_MEDIA_DIR:-$HOME/Projects/warlords-media}; D=$1; cd "$(dirname "$0")/../../../.."; W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
a(){ node hub/server/art-cli.js add barbarians "$@" --author claude > /dev/null; }
high(){ # unit piece file task reason
 local t='{"provider":"tripo","model":"v3.5-20261108","task":"'$4'"}'; [ -n "$4" ] || t='{"provider":"blender","script":"make_spear.py"}'
 cp $D/renders/$3-sheet.png $W/$2-high-sheet.png; cp $D/high/$3-high.glb $W/$2-high.glb
 a $1 model $2 $W/$2-high-sheet.png --from views/$2@v001 --tool "$t" --verdict pass --reason "$5"
 [ -f $D/renders/$3-closeups.png ] && cp $D/renders/$3-closeups.png $W/$2-high-closeups.png && a $1 model $2 $W/$2-high-closeups.png --version v001
 a $1 model $2 $W/$2-high.glb --version v001; }
light(){ # unit media-name reason pieces...
 local u=$1 m=$2 r=$3 from; shift 3; from=$(printf 'model/%s@v001,' "$@"); cp $D/renders/$m-light-all.png $W/light-sheet.png
 a $u model light $W/light-sheet.png --from ${from%,} --tool '{"provider":"blender","script":"make_light.py"}' --verdict pass --reason "$r"
 [ -f $D/renders/$m-light-closeups.png ] && cp $D/renders/$m-light-closeups.png $W/light-closeups.png && a $u model light $W/light-closeups.png --version v001
 for p in "$@"; do a $u model light $D/light/$m/$p-light.glb --version v001; done; }
M="Shape, face, clothes and paint of the approved views; gloss of the skin lowered in the picture"
high reaver body reaver-body 01a2c46c-a0eb-7e08-8ff3-b7a29eeed608 "$M"
high reaver axe reaver-axe 01a2c46e-5cf0-784d-a169-2130609c2971 "Clean shaft, blade edge-on along it, point and ball of the views"
high thrall body thrall-body 01a2c46c-ad19-76a2-9289-13b45db04cfc "$M"
high rider body rider-body 01a2c46c-b928-7486-be9b-0d4e910f67fc "$M"
high rider horse rider-horse 01a2c46c-c526-702a-aa15-9da77ca20b50 "Coat, mane, bridle, saddle and cloth of the approved views"
high rider spear rider-spear "" "Follows the outlines and colours of the approved views"
high war-dog body war-dog-body 01a2c46e-50f7-7395-8fbe-53d737de266b "Row of plates, teeth and spots of the approved views"
high titan-barbarian body titan-body 01a2c46e-2d96-707f-ab07-63e50739a61f "$M; helmet back from orange to bronze"
high titan-barbarian horse titan-horse 01a2c46e-31bc-7cd8-b516-4da89c234d6e "Coat, mane and band of the tail of the approved views"
high titan-barbarian wing titan-wing 01a2c46e-36fc-7572-9d06-f83155cd6594 "Bands, feathers and dark tips of the approved views; the left one"
high titan-barbarian spear titan-spear "" "Follows the outlines and colours of the approved views"
light reaver reaver "5,900 of 6,000 triangles" body axe
light thrall thrall "5,850 of 6,000 triangles" body
light rider rider "5,839 of 6,000 triangles" body horse spear
light war-dog war-dog "5,848 of 6,000 triangles" body
light titan-barbarian titan "5,887 of 6,000 triangles, the wing counted twice" body horse wing spear
node hub/server/art-cli.js validate
