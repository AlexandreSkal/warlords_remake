#!/usr/bin/env bash
# Build the spike's C++ module and run the Warlords automation tests.
# Close the editor first: it holds the module open.
set -euo pipefail
engine="${UE_ROOT:-$HOME/UnrealEngine/UE_5.9}"
project="$(cd "$(dirname "$0")/../WarlordsSpike" && pwd)/WarlordsSpike.uproject"
if pgrep -af UnrealEditor | grep -qF "$project"; then echo "close the editor of this project first"; exit 1; fi
"$engine/Engine/Build/BatchFiles/Linux/Build.sh" WarlordsSpikeEditor Linux Development "$project" -waitmutex | tail -25
log="$(mktemp)"
"$engine/Engine/Binaries/Linux/UnrealEditor-Cmd" "$project" -nullrhi -unattended -nosplash -nosound \
  -ExecCmds="Automation RunTests ${1:-Warlords}; Quit" -stdout > "$log" 2>&1 || true
grep -E "LogAutomationController: .*(Error|Expected|Result=)|No automation tests" "$log" | cut -c1-220 || true
grep -q "Result={Success}" "$log" && ! grep -qE "Result=\{(Fail|Error)" "$log" || { echo "FAILED; log: $log"; exit 1; }
echo "tests passed"
