#!/usr/bin/env bash
# Final concept, T-pose and four views of a unit in the Hub, approved by the agent of T607: add_body.sh <unit> <folder of draw_body.sh> <folder of draw_option.sh> <option>
set -euo pipefail
root=$(cd "$(dirname "$0")/../../.." && pwd); unit=$1 b=$2/$1 o=$3/$1-$4 x=$4
art() { node "$root/hub/server/art-cli.js" "$@"; }
add() { art add humans "$unit" "$@" --author claude --tool '{"provider":"codex","model":"ImageGen"}' --verdict pass --reason "Looked at against parts.txt" | tee /dev/stderr | grep -o 'v[0-9][0-9][0-9]' | head -1; }
[ -s "$b/front-2048.png" ] || python3 "$root/art/concepts/dwarves/hero-looks/final/finish.py" "$b/front.png" "$b/front-2048.png"
cp "$b/front-2048.png" "$b/character-front.png"; cp "$b/views/front.png" "$b/body-tpose-front.png"
v=$(add concept character "$b/character-front.png" --from "concept/option-$x@v001" --note "Strict front, empty hands. The battle is that of the option: same design")
art add humans "$unit" concept character "$o/in-game.png" --version "$v"
art approve humans "$unit" concept character "$v"; art step humans "$unit" concept done --author claude | head -1
t=$(add concept body "$b/body-tpose-front.png" --from "concept/character@$v"); art approve humans "$unit" concept body "$t"
w=$(add views body "$b/views/front.png" --from "concept/body@$t" --note "Right side: the left one mirrored")
for s in left back right; do art add humans "$unit" views body "$b/views/$s.png" --version "$w"; done; art approve humans "$unit" views body "$w"
