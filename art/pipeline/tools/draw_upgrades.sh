#!/usr/bin/env bash
# Draw every picture of art/concepts/<race>/upgrades/drawings.tsv that is not in <folder> yet (T553):
#   draw_upgrades.sh <race> <folder> [building]
# A line of the list is: building, slot, WBC2 code, what it shows. Four at a time. Exit code 75: image limit;
# run it again later and it goes on where it stopped. Look at each picture, then add it with upgrade-cli.js.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); race=$1 folder=$(realpath -m "$2") only=${3:-}
reference=${HUB_REFERENCE_DIR:-$here/../../../reverse-engineering/extracted}/icons/upgrades/$race
mkdir -p "$folder"; rm -f "$folder/.limit"
export here folder reference
one() {
  IFS=$'\t' read -r building slot code shows <<< "$1"
  out="$folder/$building.$slot.png"
  [ -s "$out" ] || [ -e "$folder/.limit" ] && return 0
  "$here/draw_upgrade.sh" "$reference/$code.png" "$out" "$shows" && echo "$out" || { [ $? -ne 75 ] || touch "$folder/.limit"; }
}
export -f one
grep -P "^${only:-[^\t]+}\t" "$here/../../concepts/$race/upgrades/drawings.tsv" | tr '\n' '\0' | xargs -0 -P 4 -I{} bash -c 'one "$1"' _ {}
[ ! -e "$folder/.limit" ] || { rm "$folder/.limit"; exit 75; }
