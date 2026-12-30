#!/usr/bin/env bash
# Put the T-pose, the gear and the views of the Minotaurs in the Hub, for review (T637). Files come from cut.py.
set -euo pipefail
cd "$(dirname "$0")/../../../.."
export HUB_ART_MEDIA_DIR=$HOME/Projects/warlords-media
V=$HUB_ART_MEDIA_DIR/minotaurs-concepts/views; TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
TOOL='{"provider":"tripo-studio","model":"GPT Image 2.5"}'
hub(){ node hub/server/art-cli.js "$@"; }
piece(){ # unit piece source picture reason
  local d=$V/$1/$2 out c w s
  cp "$d/$( [ "$1/$2" = basilisk/body ] && echo left || echo front ).png" "$TMP/$4"
  out=$(hub add minotaurs "$1" concept "$2" "$TMP/$4" --author claude --from "$3" --tool "$TOOL" --verdict pass --reason "$5"); echo "$out"
  c=$(grep -oE 'v[0-9]{3}' <<<"$out" | head -1)
  out=$(hub add minotaurs "$1" views "$2" "$d/front.png" --author claude --from "concept/$2@$c" --tool "$TOOL" --verdict pass --reason "$5"); echo "$out"
  w=$(grep -oE 'v[0-9]{3}' <<<"$out" | head -1)
  for s in left back right; do hub add minotaurs "$1" views "$2" "$d/$s.png" --version "$w" --author claude; done
}
B="T-pose, palms down, empty hands; four views of one height, arms of one length"
G="Piece of its own, upright, in the design of the approved sheet; the mirrored sides are named in tasks/T637"
piece minotaur       body     concept/character@v002 body-tpose-front.png "$B"
piece minotaur       flail    concept/character@v002 gear-flail.png "$G"
piece minotaur-king  body     concept/character@v001 body-tpose-front.png "$B"
piece minotaur-king  axe      concept/character@v001 gear-axe.png "$G"
piece minatour-hero  body     concept/character@v001 body-tpose-front.png "$B"
piece minatour-hero  axe      concept/character@v001 gear-axe.png "$G"
piece minatour-hero  standard concept/character@v001 gear-standard.png "$G"
piece horned-skull   body     concept/character@v001 body-tpose-front.png "$B"
piece horned-skull   staff    concept/character@v001 gear-staff.png "$G"
piece basilisk       body     concept/character@v001 body-stand-left.png "Neutral stand on four legs; right side is the left one mirrored"
piece titan-minotaur body     concept/character@v001 gear-cauldron.png "Skull and wagon without wheels, ropes and bearers; right side is the left one mirrored"
piece titan-minotaur wheel    concept/character@v001 gear-wheel.png "$G"
piece titan-minotaur bearer   concept/character@v001 body-tpose-front.png "$B"
