#!/usr/bin/env bash
# Play L_TerrainLook without a window and take pictures through the RTS camera.
#   capture_look.sh <out-dir> ["name right up width turn;..."] [film frames]
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
engine="${UE_ROOT:-$HOME/UnrealEngine/UE_5.9}"
log="${UE_LOG:-/tmp/claude-1000/ue_look.log}"
mkdir -p "$1"
export LOOK_OUT="$(realpath "$1")" LOOK_FILM="${3:-0}"
export LOOK_SHOTS="${2:-default 0 0 4000 0;swamp -62 -8 4500 0;lake -46 -60 6000 0;desert 54 -62 5000 0;snow 54 54 5000 0;forest -50 54 5000 0;dead 34 -10 4000 0}"
timeout "${LOOK_TIMEOUT:-500}" "$engine/Engine/Binaries/Linux/UnrealEditor" "$here/../WarlordsSpike/WarlordsSpike.uproject" \
  "${LOOK_MAP:-/Game/Warlords/Maps/L_TerrainLook}" -game -vulkan -RenderOffscreen -unattended -nosplash -nosound -ResX=1920 -ResY=1080 -ForceRes \
  -benchmark -fps=30 -ExecCmds="py $here/ue/${LOOK_CHECK:-capture_look.py}" > "$log" 2>&1 || true
grep -aE 'LogPython: (LOOK|Error|Trace)|Traceback|rror:' "$log" | tail -20
grep -aq 'LOOK DONE' "$log"
