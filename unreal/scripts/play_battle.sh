#!/usr/bin/env bash
# Big armies on an open field (T279), to look at or to time, recorded for the Hub
# (/production/matches).
#   play_battle.sh 500          500 against 500, in a window
#   play_battle.sh 200 8        eight armies of 200
#   play_battle.sh 500 2 --run  without a window or graphics: only the rules
# LONGEST (900): seconds of play after which --run ends without a winner.
# The map once in each checkout, after the C++:
#   F=scripts/ue/build_field_map.py; scripts/headless.sh $F "$F --nav-build" "$F --save"
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
engine="${UE_ROOT:-$HOME/UnrealEngine/UE_5.9}"
project="$here/../WarlordsSpike/WarlordsSpike.uproject"
army="${1:?how many units in each army?}"; armies="${2:-2}"
[[ "$army" =~ ^[1-9][0-9]*$ && "$armies" =~ ^[2-8]$ ]] || { echo "units of one army, then 2 to 8 armies"; exit 1; }
[ -f "$here/../WarlordsSpike/Content/Warlords/Maps/L_Field.umap" ] || { echo "no L_Field yet: see the top of this script"; exit 1; }
map="/Game/Warlords/Maps/L_Field?Battle=$army?Armies=$armies"
name="battle-${armies}x$army"
build="$(git -C "$here" rev-parse --short HEAD)"
if [ "${3:-}" != "--run" ]; then
  exec "$engine/Engine/Binaries/Linux/UnrealEditor" "$project" "$map" -game -vulkan -windowed -ResX=1920 -ResY=1080 -nosplash -WarBatch="$name" -WarBuild="$build"
fi
# Waits for free memory first, 75 when there is none ("Memory of the PC" in agents/README.md).
[ -n "${WARLORDS_RAM_HELD:-}" ] || exec "$here/../../agents/with-ram.py" "${WARLORDS_RAM:-match}" -- "$here/$(basename "$0")" "$@"
out="${MATCHES_DIR:-$here/../../../warlords-media/matches}"
mkdir -p "$out/logs"; out="$(realpath "$out")"; log="$out/logs/$name.log"
timeout "${MATCH_TIMEOUT:-1800}" "$engine/Engine/Binaries/Linux/UnrealEditor-Cmd" "$project" "$map" -game -nullrhi -unattended -WarSky=fine -nosplash -nosound \
  -benchmark -fps=20 -stdout -WarRecord="$out" -WarBatch="$name" -WarBuild="$build" -WarLongest="${LONGEST:-900}" -WarQuit > "$log" 2>&1 || true
grep -aq 'The record of this match: /' "$log" || { echo "BROKEN, see $log"; exit 1; }
grep -aoE 'The match is over: .*' "$log" || echo "no winner in time"
rm "$log"
