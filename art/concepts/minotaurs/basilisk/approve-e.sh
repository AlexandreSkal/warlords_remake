#!/usr/bin/env bash
# Option E of the Basilisk, its body and views, approved by the owner in the chat, 2026-12-29: "aprovado o basilisco, pode seguir pro 3D" (T655)
set -e; cd "$(git rev-parse --show-toplevel)"; export HUB_ART_MEDIA_DIR=$HOME/Projects/warlords-media
a(){ node hub/server/art-cli.js "$@"; }; T='{"provider":"tripo-studio","model":"GPT Image 2.5"}'
W=$(mktemp -d); trap 'rm -rf "$W"' EXIT; S=content/art/minotaurs/basilisk/concept/option-e/v002
cp content/art/minotaurs/basilisk/views/body/v002/left.png $W/character-front.png; cp $S/sheet.png $S/in-game.png $W/
a approve minotaurs basilisk concept option-e v002
v=$(a add minotaurs basilisk concept character $W/character-front.png --author claude --from concept/option-e@v002 --tool "$T" --verdict pass --reason "The lizard the owner approved (chat, 2026-12-29), seen from its left" | grep -oE 'v[0-9]{3}' | head -1)
for f in sheet in-game; do a add minotaurs basilisk concept character $W/$f.png --author claude --version $v; done
a approve minotaurs basilisk concept character $v
# body and views count as older than the approved concept until they name it: the same pictures once more, v003
W2=$(mktemp -d); cp content/art/minotaurs/basilisk/concept/body/v002/body-stand-left.png $W2/; cp content/art/minotaurs/basilisk/views/body/v002/*.png $W2/
b=$(a add minotaurs basilisk concept body $W2/body-stand-left.png --author claude --from concept/character@$v,concept/option-e@v002 --tool "$T" --verdict pass --reason "v002, approved by the owner (chat, 2026-12-29), unchanged" | grep -oE 'v[0-9]{3}' | head -1); a approve minotaurs basilisk concept body $b
w=$(a add minotaurs basilisk views body $W2/front.png --author claude --from concept/body@$b --tool "$T" --verdict pass --reason "v002, approved by the owner (chat, 2026-12-29), unchanged" | grep -oE 'v[0-9]{3}' | head -1)
for s in left back right; do a add minotaurs basilisk views body $W2/$s.png --author claude --version $w; done; a approve minotaurs basilisk views body $w; rm -r $W2
for s in gear views; do a step minotaurs basilisk $s --author claude; done; a validate
