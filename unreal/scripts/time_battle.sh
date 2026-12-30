#!/usr/bin/env bash
# Time battles of the real match without a window (T260): two armies from
# warlords.Battle on L_TerrainLook with the screen of a match, 1920x1080.
#   time_battle.sh <out-dir> [units a side ...]      default: 50 100 200 400
# LOOK_CVARS="cvar 1,cvar 2" sets console variables first; LOOK_WIDTH the
# ground seen across the screen in cm (6000); LOOK_PLACE "x y" the middle.
# LOOK_MARCH "dx dy": the armies do not fight, both walk that far (part march).
# LOOK_OPTIONS="?Fog=hidden": more of the address of the map, here with the fog of war.
# LOOK_SHOOTER="troll": who stands in every second row, in place of the crossbows (T679).
# Nothing else should use the machine, or the numbers are too high.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
out="$(realpath -m "$1")"; shift
mkdir -p "$out"
csv="$here/../WarlordsSpike/Saved/Profiling/CSV"
for side in "${@:-50 100 200 400}"; do
  for n in $side; do
    rm -f "$csv"/*.csv
    LOOK_SIDE="$n" LOOK_CHECK=time_battle.py UE_LOG="$out/$n.log" LOOK_TIMEOUT="${LOOK_TIMEOUT:-900}" \
      LOOK_MAP="/Game/Warlords/Maps/L_TerrainLook?game=/Script/WarlordsSpike.WarGameMode?Hero=none${LOOK_OPTIONS:-}" \
      "$here/capture_look.sh" "$out" > /dev/null || { echo "$n a side: the run failed, see $out/$n.log"; continue; }
    mv "$csv"/*.csv "$out/$n.csv"
    python3 "$here/time_battle_table.py" "$out/$n.log" "$out/$n.csv" "$n"
  done
done
