#!/usr/bin/env bash
# Play the first match, L_Match: Dwarves against the computer.
#   play_match.sh                    in a window
#   play_match.sh --check <out-dir>  without one: checks the starts, the way
#     between them and the nav mesh around a new building, and takes pictures
# Build it first: build_and_test.sh Warlords.Game, and the map as told in
# ue/build_match_map.py. More arguments go to the game.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
engine="${UE_ROOT:-$HOME/UnrealEngine/UE_5.9}"
project="$here/../WarlordsSpike/WarlordsSpike.uproject"
map=/Game/Warlords/Maps/L_Match
[ -f "$here/../WarlordsSpike/Content/Warlords/Maps/L_Match.umap" ] || { echo "no L_Match yet: see ue/build_match_map.py"; exit 1; }
if [ "${1:-}" != "--check" ]; then
  exec "$engine/Engine/Binaries/Linux/UnrealEditor" "$project" "$map" -game -vulkan -windowed -ResX=1920 -ResY=1080 -nosplash "$@"
fi
[ -n "${2:-}" ] || { echo "--check needs a folder for the pictures"; exit 1; }
log="${UE_LOG:-/tmp/claude-1000/ue_match.log}"
mkdir -p "$2"
MATCH_OUT="$(realpath "$2")"
export MATCH_OUT
timeout "${MATCH_TIMEOUT:-400}" "$engine/Engine/Binaries/Linux/UnrealEditor" "$project" "$map" -game -vulkan -RenderOffscreen \
  -unattended -nosplash -nosound -ResX=1920 -ResY=1080 -ForceRes -benchmark -fps=30 "${@:3}" \
  -ExecCmds="py $here/ue/check_match.py" > "$log" 2>&1 || true
grep -aE 'LogPython: (MATCH|Error|Trace)|Traceback|LogWar: |LogPython: Error' "$log" | sed 's/^\[[^]]*\]\[[^]]*\]//' | tail -60
grep -aq 'MATCH DONE' "$log" && ! grep -aq 'MATCH FAIL' "$log"
