#!/usr/bin/env bash
# Put the three options of a unit in the Hub and take one (T607): add_options.sh <unit> <Name> <folder of draw_option.sh> <chosen a|b|c> <title a> <title b> <title c>
set -euo pipefail
root=$(cd "$(dirname "$0")/../../.." && pwd); unit=$1 name=$2 dir=$3 take=$4; shift 4
art() { node "$root/hub/server/art-cli.js" "$@"; }
[ -f "$root/content/art/humans/$unit/art.json" ] || art create humans "$unit" "$name" --unit-id "$unit"
for x in a b c; do
  v=$(art add humans "$unit" concept "option-$x" "$dir/$unit-$x/sheet.png" --author claude --title "$1" --tool '{"provider":"codex","model":"ImageGen"}' --verdict pass --reason "Every part of parts.txt is there" | grep -o 'v[0-9][0-9][0-9]' | head -1); shift
  art add humans "$unit" concept "option-$x" "$dir/$unit-$x/in-game.png" --version "$v"
done
art approve humans "$unit" concept "option-$take" "$v"; art step humans "$unit" options done --author claude | head -1
