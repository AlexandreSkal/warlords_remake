#!/usr/bin/env bash
# Concept, body, horse, gear and views of a rider, the Pegasus or the Hero in the Hub, approved by the agent of T607:
# add_pieces.sh <unit> <folder of draw_pieces.py> <folder of draw_option.sh> <option a|b|c>
set -euo pipefail
root=$(cd "$(dirname "$0")/../../.." && pwd); unit=$1 b=$2/$1 o=$3/$1-$4 x=$4; t=$(mktemp -d); trap 'rm -rf "$t"' EXIT
art() { node "$root/hub/server/art-cli.js" "$@"; }
add() { art add humans "$unit" "$@" --author claude --tool '{"provider":"codex","model":"ImageGen"}' --verdict pass --reason "Looked at against parts.txt" | tee /dev/stderr | grep -o 'v[0-9][0-9][0-9]' | head -1; }
one() { # <concept|views> <name> <from> <title> <target name=picture>... : one version of all these files, approved
  local group=$1 name=$2 from=$3 title=$4 v="" each; shift 4
  for each in "$@"; do
    case ${each#*=} in /*) cp "${each#*=}" "$t/${each%%=*}" ;; *) cp "$b/${each#*=}" "$t/${each%%=*}" ;; esac
    [ -n "$v" ] && art add humans "$unit" "$group" "$name" "$t/${each%%=*}" --version "$v" > /dev/null || v=$(add "$group" "$name" "$t/${each%%=*}" --from "$from" ${title:+--title "$title"})
  done
  art approve humans "$unit" "$group" "$name" "$v"; last=$v
}
mirror() { [ -s "$b/$2" ] || magick "$b/$1" -flop "$b/$2"; }
one concept character "concept/option-$x@v001" "" character-front.png=front.png "in-game.png=$(realpath "$o")/in-game.png"
c="concept/character@$last"
art step humans "$unit" concept done --author claude | head -1
case $unit in
  pegasus)
    mirror body-left.png body-right.png
    one concept body "$c" "" body-front.png=front.png
    one views body "concept/body@$last" "" front.png=front.png left.png=body-left.png back.png=body-back.png right.png=body-right.png top.png=body-top.png ;;
  human-hero)
    mirror side.png side-right.png
    one concept body "$c" "" body-tpose-front.png=tpose.png
    one views body "concept/body@$last" "" front.png=tpose.png left.png=side.png back.png=back.png right.png=side-right.png
    one concept standard "$c" "Standard of the lion" gear-standard.png=standard.png
    one views standard "concept/standard@$last" "Standard of the lion" front.png=standard.png back.png=standard-back.png ;;
  *)
    mirror rider-left.png rider-right.png; mirror horse-left.png horse-right.png
    one concept body "$c" "" body-tpose-front.png=rider-front.png
    one views body "concept/body@$last" "" front.png=rider-front.png left.png=rider-left.png back.png=rider-back.png right.png=rider-right.png
    one concept horse "$c" "Horse with its gear" horse-left.png=horse-left.png
    one views horse "concept/horse@$last" "Horse with its gear" front.png=horse-front.png left.png=horse-left.png back.png=horse-back.png right.png=horse-right.png ;;
esac
[ ! -s "$b/sword.png" ] || one concept sword "$c" "Sword" gear-sword.png=sword.png
if [ -s "$b/shield.png" ]; then
  one concept shield "$c" "Shield" gear-shield.png=shield.png
  one views shield "concept/shield@$last" "Shield" front.png=shield.png back.png=shield-back.png
fi
art step humans "$unit" gear done --author claude | head -1; art step humans "$unit" views done --author claude | head -1
