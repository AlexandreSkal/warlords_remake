#!/usr/bin/env bash
# Play the screen of a match (T256) without a window: true clicks and keys on
# L_TerrainLook, with pictures of the screen at 1920x1080 in <out-dir>.
#   check_hud.sh <out-dir> [width height]
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
engine="${UE_ROOT:-$HOME/UnrealEngine/UE_5.9}"
# Waits for free memory first, 75 when there is none ("Memory of the PC" in agents/README.md).
[ -n "${WARLORDS_RAM_HELD:-}" ] || exec "$here/../../agents/with-ram.py" "${WARLORDS_RAM:-unreal}" -- "$here/$(basename "$0")" "$@"
log="${UE_LOG:-/tmp/claude-1000/ue_hud.log}"
mkdir -p "$1"
HUD_OUT="$(realpath "$1")"
export HUD_OUT
timeout "${HUD_TIMEOUT:-400}" "$engine/Engine/Binaries/Linux/UnrealEditor" "$here/../WarlordsSpike/WarlordsSpike.uproject" \
  "/Game/Warlords/Maps/L_TerrainLook?game=/Script/WarlordsSpike.WarGameMode?Hero=none" -game -vulkan -RenderOffscreen -unattended -WarSky=fine -nosplash -nosound \
  -ResX="${2:-1920}" -ResY="${3:-1080}" -ForceRes -benchmark -fps=30 -ExecCmds="py $here/ue/check_hud.py" > "$log" 2>&1 || true
grep -aE 'LogWar: .*HUD|LogPython: (HUD|Error|Trace)|Traceback|LogPython: Error' "$log" | sed 's/^\[[^]]*\]\[[^]]*\]//' | cut -c1-260
grep -aq 'HUD DONE' "$log" && ! grep -aq 'HUD FAIL' "$log"
