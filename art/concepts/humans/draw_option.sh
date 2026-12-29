#!/usr/bin/env bash
# One of the three options of a human unit with Codex (T607): draw_option.sh <unit> <a|b|c> <work folder>. Exit 75: image limit.
# The words of the unit are in <unit>/parts.txt. Set REFERENCE to reverse-engineering/extracted of the primary checkout.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../../.." && pwd); unit=$1 x=$2; mkdir -p "$3/$unit-$x"; w=$(realpath "$3/$unit-$x")
[ ! -s "$w/in-game.png" ] || exit 0
reference=${REFERENCE:-$root/reverse-engineering/extracted}; peasant=$root/content/art/humans/peasant/concept/character/v001
for r in humans neutral; do [ ! -s "$reference/reference-sheets/$r/$unit.png" ] || cp "$reference/reference-sheets/$r/$unit.png" "$w/original.png"; done
cp "$peasant/character-front.png" "$w/peasant.png"; cp "$peasant/in-game.png" "$w/battle.png"
PEOPLE=$(node "$root/hub/server/art-cli.js" prompt humans) python3 - "$here/option-prompt.txt" "$here/$unit/parts.txt" "$x" > "$w/prompt.txt" <<'P'
import os, sys
text, x = open(sys.argv[1]).read(), sys.argv[3].upper()
parts = dict(line.rstrip("\n").split(": ", 1) for line in open(sys.argv[2]) if ": " in line)
for key in ("SUBJECT", "SCALE", "PARTS", "GEAR", "HOLDS", "ACTION"):
    text = text.replace("@" + key + "@", parts[key])
print(text.replace("@OPTION@", parts[x]).replace("@PEOPLE@", os.environ["PEOPLE"]))
P
(cd "$w"; timeout 1500 codex exec --skip-git-repo-check -s workspace-write -C "$w" -i original.png -i peasant.png -i battle.png - < prompt.txt > log.txt 2>&1) || true
[ ! -s "$w/in-game.png" ] || { echo "$w"; exit 0; }
! grep -q "usage_limit_reached\|hit your usage limit" "$w/log.txt" || { echo "image limit" >&2; exit 75; }
tail -5 "$w/log.txt" >&2; exit 1
