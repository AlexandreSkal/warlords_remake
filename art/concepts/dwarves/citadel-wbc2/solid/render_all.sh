#!/usr/bin/env bash
# Every picture of the three options: render_all.sh <work folder> <warlords-media> [scale] [options, abc]
# JOBS at a time (default 2), to leave memory for the others who work on this PC. Pictures that exist are kept.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); work=$1 media=$2 k=${3:-1} kinds=${4:-abc}
for v in front,high back game; do for x in $(grep -o . <<< "$kinds"); do
  [ -f "$work/$x/${v##*,}.png" ] || { mkdir -p "$work/$x"; echo "nice blender -b --factory-startup --python-exit-code 1 -t 10 -P $here/citadel.py -- $x $v $work/$x $media $k > $work/$x/log-${v%%,*}.txt 2>&1 || { echo FAILED $x $v; exit 255; }"; }
done; done | xargs -r -P "${JOBS:-2}" -d '\n' -n 1 bash -c
for x in $(grep -o . <<< "$kinds"); do
  magick "$work/$x/front.png" "$work/$x/high.png" "$work/$x/back.png" -background white -alpha remove -alpha off +append +repage "$work/$x/sheet.png"
  magick "$work/$x/game.png" -alpha off "$work/$x/in-game.png"
done
