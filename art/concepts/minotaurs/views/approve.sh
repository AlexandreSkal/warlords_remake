#!/usr/bin/env bash
# The six options and concepts, approved by the owner in the chat, 2026-12-29 (T637)
cd "$(git rev-parse --show-toplevel)"; export HUB_ART_MEDIA_DIR=$HOME/Projects/warlords-media
a(){ node hub/server/art-cli.js "$@"; }; H=$HUB_ART_MEDIA_DIR/minotaurs-concepts/hub; T='{"provider":"tripo-studio","model":"GPT Image 2.5"}'
for u in minotaur minotaur-king minatour-hero horned-skull basilisk titan-minotaur; do v=v001; [ $u = minotaur ] && v=v002
 a approve minotaurs $u concept option-a $v
 a add minotaurs $u concept character $H/$u/character-front.png --author claude --from concept/option-a@$v --tool "$T" --verdict pass --reason "The first view of the sheet the owner approved (chat, 2026-12-29), cut out"
 for f in sheet in-game; do a add minotaurs $u concept character $H/$u/$f.png --author claude --version $v; done
 a approve minotaurs $u concept character $v
 for s in options concept; do a step minotaurs $u $s --author claude; done; done
a validate
