#!/usr/bin/env bash
# From the big drawings of T629 to the Hub, option A of each unit, for review. Needs the pictures in the media folder.
set -e; cd "$(git rev-parse --show-toplevel)"; export HUB_ART_MEDIA_DIR=$HOME/Projects/warlords-media
M=$HUB_ART_MEDIA_DIR/minotaurs-concepts; T='{"provider":"tripo-studio","model":"GPT Image 2.5"}'; A="node hub/server/art-cli.js"
p(){ # unit, sheet, battle, version, name (only for a new unit), title, verdict, reason
  H=$M/hub/$1; mkdir -p $H; magick $M/$2.jpg -resize 2560x $H/sheet.png; magick $M/$3.jpg -resize 1672x $H/in-game.png
  [ -z "$5" ] || $A create minotaurs $1 "$5" --unit-id $1
  $A add minotaurs $1 concept option-a $H/sheet.png --author claude --title "$6" --tool "$T" --verdict $7 --reason "$8"
  $A add minotaurs $1 concept option-a $H/in-game.png --author claude --version $4; }
p "$@"
