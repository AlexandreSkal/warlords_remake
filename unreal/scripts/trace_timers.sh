#!/usr/bin/env bash
# The costliest timers of the game thread (or of THREADS=...) while the army of
# time_army.py walks, in ms per frame.
#   trace_timers.sh <file.utrace> [how many]
set -euo pipefail
engine="${UE_ROOT:-$HOME/UnrealEngine/UE_5.9}"
# It draws nothing, but wants a display.
export DISPLAY="${DISPLAY:-:0}" XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-/run/user/$(id -u)}"
[ -n "${XAUTHORITY:-}" ] || export XAUTHORITY="$(ls /run/user/$(id -u)/xauth_* 2>/dev/null | head -1)"
trace="$(realpath "$1")"
csv="${trace%.utrace}.csv"
timeout 100 "$engine/Engine/Binaries/Linux/UnrealInsights" -OpenTraceFile="$trace" -NoUI -AutoQuit -unattended \
  -ExecOnAnalysisCompleteCmd="TimingInsights.ExportTimerStatistics $csv -region=walk -threads=${THREADS:-GameThread}" -log > "${trace%.utrace}.log" 2>&1 || true
python3 - "$csv" "${2:-45}" <<'P'
import csv, sys
rows = list(csv.DictReader(open(sys.argv[1])))
num = lambda r, k: float(r[k])
frames = next((num(r, "Count") for r in rows if r["Name"] == "FEngineLoop::Tick"), None) or 60
print(f"{frames:.0f} frames; ms per frame: with children, own, calls per frame")
for r in sorted(rows, key=lambda r: -num(r, "Incl"))[: int(sys.argv[2])]:
    print(f"{num(r, 'Incl') / frames * 1000:8.2f} {num(r, 'Excl') / frames * 1000:8.2f} {num(r, 'Count') / frames:8.1f}  {r['Name'][:90]}")
P
