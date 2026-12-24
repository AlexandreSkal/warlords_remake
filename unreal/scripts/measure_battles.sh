#!/usr/bin/env bash
# Fight the test battles (content/mechanics/test-battles.json) without a window
# and print who wins, as a table (T277). Build first: build_and_test.sh.
#   measure_battles.sh [fights of each battle, 20] [battle id]
# The fights are shared among four processes; the same dice give the same table.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
engine="${UE_ROOT:-$HOME/UnrealEngine/UE_5.9}"
runs="${1:-20}"; parts=4
[ "$runs" -ge "$parts" ] || parts=1
each=$(( (runs + parts - 1) / parts ))
out="$(mktemp -d)"
for ((part = 0; part < parts; ++part)); do
  "$engine/Engine/Binaries/Linux/UnrealEditor-Cmd" "$here/../WarlordsSpike/WarlordsSpike.uproject" -nullrhi -unattended -nosplash -nosound \
    -WarRuns="$each" -WarFirst=$((1 + part * each)) ${2:+-WarBattle="$2"} \
    -ExecCmds="Automation RunTests Warlords.Balance; Quit" -stdout > "$out/$part.log" 2>&1 &
done
wait
python3 "$here/measure_battles_table.py" "$out"/*.log || { echo "logs: $out"; exit 1; }
