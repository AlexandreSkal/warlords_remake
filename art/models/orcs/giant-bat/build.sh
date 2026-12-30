#!/bin/bash
# Everything of the Giant Bat again after a change in shape.py, about three minutes: build.sh <work folder>   (start it with agents/with-ram.py 8 -- ...)
# <work>/high/out: high detail body, wing and set; rig: light bat with bones; light: light set; clips; pieces: straight pictures (concept guides, body, wing, bat).
set -eo pipefail; w=$(realpath -m "$1"); cd "$(dirname "$0")"; here=$PWD; fb=../../dwarves/aafb; media=~/Projects/warlords-media/art/dwarves/aafb; export TMPDIR="$w/tmp"; mkdir -p "$w"/{tmp,high}
b() { local log="$w/$1.log"; shift; blender -b --factory-startup --python-exit-code 1 -P "$@" > "$log" 2>&1 || { echo "FAILED, see $log"; return 1; }; }
cp "$media/model/body/v001/body-multiview.glb" "$w/high/body-high.glb"; cp "$media/model/wing/v001/wing-multiview.glb" "$w/high/wing-high.glb"
[ -f "$w/high/firebat-high-set.glb" ] || b set $fb/light/make_set.py -- "$w/high" "$w/high/firebat-high-set.glb" high
high() { b high high_set.py -- "$w/high/firebat-high-set.glb" "$w/high/out" && for k in concept body wing bat; do b pieces-$k pieces.py -- "$w/high/out/high-set.glb" "$w/pieces/$k" $k || return 1; for f in "$w/pieces/$k"/*.png; do magick "$f" -background white -flatten "$f"; done; done; }
low() { b rig make_bat.py -- "$media/rig/body/v002/aafb.blend" "$w/rig" && b light high_set.py -- "$media/model/light/v002/light-set.glb" "$w/light" light && b check $fb/rig/verify.py -- "$w/rig" "$w/light/light-set.glb" giant-bat GiantBat && grep RESULT "$w/check.log" && "$here/animation/build.sh" "$w/rig" "$w/clips"; }
high & p=$!; low || { wait $p; exit 1; }; wait $p; echo "BUILD done"
