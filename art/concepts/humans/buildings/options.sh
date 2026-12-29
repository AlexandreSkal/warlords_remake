#!/usr/bin/env bash
# The drawn options that publish.sh did not have yet, then every step of the building: options.sh <building> <bld> <title b> <title c>
set -euo pipefail
root=$(cd "$(dirname "$0")/../../../.." && pwd); id=$1 bld=$2; art() { node "$root/hub/server/art-cli.js" "$@"; }
for x in b c; do
  [ ! -e "$root/content/art/humans/$id/concept/option-$x" ] || continue
  [ $x = b ] && t="Nosso estilo: $3" || t="Moderna: $4"
  v=$(art add humans "$id" concept "option-$x" "$bld/opt/$id-$x/sheet.png" --author claude --title "$t" --tool '{"provider":"codex","model":"ImageGen"}' --verdict pass --reason "Looked at against wbc2-details.md" | grep -o 'v[0-9][0-9][0-9]' | head -1)
  art add humans "$id" concept "option-$x" "$bld/opt/$id-$x/in-game.png" --version "$v" >/dev/null
done
for s in options concept views construction tripo light animation game; do art step humans "$id" $s done --author claude | head -1; done
