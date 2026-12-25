#!/usr/bin/env bash
# Every picture of the levels: render_all.sh <work folder> <warlords-media> [scale] [levels, 12345] [views, front,high back game]
# JOBS at a time (default 2), to leave memory for the others who work on this PC. Pictures that exist are kept.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); work=$1 media=$2 k=${3:-1} levels=${4:-12345} views=${5:-front,high back game}
for n in $(grep -o . <<< "$levels"); do for v in $views; do
  [ -f "$work/$n/${v##*,}.png" ] || { mkdir -p "$work/$n"; echo "nice blender -b --factory-startup --python-exit-code 1 -t 12 -P $here/levels.py -- $n $v $work/$n $media $k > $work/$n/log-${v%%,*}.txt 2>&1 || { echo FAILED $n $v; exit 255; }"; }
done; done | xargs -r -P "${JOBS:-2}" -d '\n' -n 1 bash -c
for n in $(grep -o . <<< "$levels"); do
  cd "$work/$n"
  [ -f back.png ] && [ -f high.png ] && magick front.png high.png back.png -background white -alpha remove -alpha off +append +repage sheet.png
  [ -f game.png ] && magick game.png -alpha off in-game.png
done
