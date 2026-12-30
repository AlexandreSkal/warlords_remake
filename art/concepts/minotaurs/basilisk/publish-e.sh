#!/usr/bin/env bash
# The Basilisk as the lizard of the Orc Titan: sheet, battle, body and views to the Hub, for review (T646). Views come from views/cut.py machine.
set -e; cd "$(git rev-parse --show-toplevel)"; export HUB_ART_MEDIA_DIR=$HOME/Projects/warlords-media
M=$HUB_ART_MEDIA_DIR/minotaurs-concepts; O=$M/basilisk-options; V=$M/views/basilisk/body; T='{"provider":"tripo-studio","model":"GPT Image 2.5"}'
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
add(){ node hub/server/art-cli.js add minotaurs basilisk "$@" --author claude; }
id(){ grep -oE 'v[0-9]{3}' | head -1; }
R="The lizard of the Titan of the Orcs, bare, with a blue stripe, as the owner asked"
magick $O/e-sheet-3.jpg -resize 2560x $TMP/sheet.png; magick $O/e-battle-1.jpg -resize 1672x $TMP/in-game.png; cp $V/left.png $TMP/body-stand-left.png
e=$(add concept option-e $TMP/sheet.png --title "The lizard of the Orc Titan" --tool "$T" --verdict pass --reason "$R" | id); add concept option-e $TMP/in-game.png --version $e
b=$(add concept body $TMP/body-stand-left.png --from concept/option-e@$e --tool "$T" --verdict pass --reason "$R; neutral stand" | id)
w=$(add views body $V/front.png --from concept/body@$b --tool "$T" --verdict pass --reason "One scale and ground line; right side is the left one mirrored" | id)
for s in left back right; do add views body $V/$s.png --version $w; done; echo "option-e $e body $b views $w"
