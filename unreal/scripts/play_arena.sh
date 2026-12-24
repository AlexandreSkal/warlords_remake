#!/usr/bin/env bash
# Play the test battles on L_Arena (T277).
#   play_arena.sh                    in a window
#   play_arena.sh --check <out-dir>  without one: true clicks on the panel, and pictures
# Build it first: build_and_test.sh Warlords.Game.Arena, and the map as told in
# ue/build_match_map.py. More arguments go to the game.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
engine="${UE_ROOT:-$HOME/UnrealEngine/UE_5.9}"
project="$here/../WarlordsSpike/WarlordsSpike.uproject"
map=/Game/Warlords/Maps/L_Arena
[ -f "$here/../WarlordsSpike/Content/Warlords/Maps/L_Arena.umap" ] || { echo "no L_Arena yet: see ue/build_match_map.py"; exit 1; }
if [ "${1:-}" != "--check" ]; then
  exec "$engine/Engine/Binaries/Linux/UnrealEditor" "$project" "$map" -game -vulkan -windowed -ResX=1920 -ResY=1080 -nosplash "$@"
fi
[ -n "${2:-}" ] || { echo "--check needs a folder for the pictures"; exit 1; }
mkdir -p "$2"
HUD_OUT="$(realpath "$2")"
export HUD_OUT HUD_ARENA=1
log="${UE_LOG:-/tmp/claude-1000/ue_arena.log}"
timeout "${ARENA_TIMEOUT:-400}" "$engine/Engine/Binaries/Linux/UnrealEditor" "$project" "$map" -game -vulkan -RenderOffscreen \
  -unattended -nosplash -nosound -ResX=1920 -ResY=1080 -ForceRes -benchmark -fps=20 -ExecCmds="py $here/ue/check_hud.py" > "$log" 2>&1 || true
grep -aE 'LogWar: .*(HUD|ARENA)|LogPython: (HUD|Error|Trace)|Traceback' "$log" | sed 's/^\[[^]]*\]\[[^]]*\]//' | cut -c1-260
grep -aq 'HUD DONE' "$log" && ! grep -aq 'HUD FAIL' "$log"
