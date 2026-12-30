#!/usr/bin/env bash
# guide.sh <giant-bat.blend> <out dir>: guide-sheet.png (four views as in sheet.png) and guide-game.png (flying, striking)
set -euo pipefail; here=$(cd "$(dirname "$0")" && pwd)
blender -b --factory-startup --python-exit-code 1 -P "$here/guide.py" -- "$1" "$2" > "$2.log" 2>&1; cd "$2"
montage 1-front.png 2-side.png 3-front-above.png 4-back-above.png -tile 2x -geometry +0+0 guide-sheet.png; montage 5-fly.png 6-strike.png -tile 2x -geometry +0+0 guide-game.png
