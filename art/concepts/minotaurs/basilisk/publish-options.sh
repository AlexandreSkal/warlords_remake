#!/usr/bin/env bash
# Options B, C and D of the new Basilisk to the Hub, for review (T646)
set -e; cd "$(git rev-parse --show-toplevel)"; export HUB_ART_MEDIA_DIR=$HOME/Projects/warlords-media
O=$HUB_ART_MEDIA_DIR/minotaurs-concepts/basilisk-options; T='{"provider":"tripo-studio","model":"GPT Image 2.5"}'; TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
p(){ magick "$O/$1-sheet-${5:-1}.jpg" -resize 2560x "$TMP/sheet.png"; node hub/server/art-cli.js add minotaurs basilisk concept option-$1 "$TMP/sheet.png" --author claude --title "$2" --tool "$T" --verdict $3 --reason "$4"; }
p b "Stone monitor" pass "Closest to WBC2, true proportions of a monitor lizard; the blue is dull, no battle picture yet"
p c "King of serpents" pass "After the myth, crown of horns and raised neck; near to a dragon, no battle picture yet"
p d "Living rock" soft_fail "Armour of basalt, widest blue seen from above; a lump under the belly and a smudged front foot in the third view, no battle picture yet"
p e "Kin of the Orc lizard" pass "Same species as the lizard of the Titan of the Orcs, asked for by the owner; the blue has to grow, no battle picture yet" 2
