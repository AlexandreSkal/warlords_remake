#!/usr/bin/env bash
# Film the effects of T280 on real units, without a window.
#   film_effects.sh <out-dir> <blood|death|fireball|stone|troll|breath> [frames] [cm across]
# Leaves <scene>.mp4 and the frames in <out-dir>/<scene>/. FX_AT="x y" moves it;
# FX_LOOK="-650 -190" turns the camera away from its middle, there to the mouth of the Dragon;
# LOOK_FPS=60 films what is fast, with twice the frames;
# LOOK_CVARS="warlords.Blood 2" changes the strength of the blood.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
frames="$1/$2"
mkdir -p "$frames"
rm -f "$frames/$2"_*.png
export FX_SCENE="$2" FX_FRAMES="${3:-150}" FX_WIDTH="${4:-1500}"
LOOK_RES="${LOOK_RES:-1280x720}" LOOK_CHECK=film_effects.py UE_LOG="${UE_LOG:-$frames/ue.log}" "$here/capture_look.sh" "$frames"
ffmpeg -v error -y -framerate "${LOOK_FPS:-30}" -pattern_type glob -i "$frames/$2_*.png" -c:v libx264 -crf 20 -pix_fmt yuv420p -movflags +faststart "$1/$2.mp4"
