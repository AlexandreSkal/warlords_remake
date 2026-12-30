#!/usr/bin/env bash
# Build the spike's C++ module and run the Warlords automation tests.
# Close the editor first: it holds the module open.
set -euo pipefail
engine="${UE_ROOT:-$HOME/UnrealEngine/UE_5.9}"
project="$(cd "$(dirname "$0")/../WarlordsSpike" && pwd)/WarlordsSpike.uproject"
if pgrep -af UnrealEditor | grep -qF "$project"; then echo "close the editor of this project first"; exit 1; fi
here="$(cd "$(dirname "$0")" && pwd)"
# Hud.Screen.Upgrade alone takes over 20 GB (T444). Without room for it, name other tests, as Warlords.Game.Hud.Screen.EyrieUpgrade.
job=unreal-tests
IFS=+ read -ra filters <<<"${1:-Warlords}"
for each in "${filters[@]}"; do [[ Warlords.Game.Hud.Screen.Upgrade != *"$each"* ]] || job=unreal-citadel; done
# Waits for free memory first, 75 when there is none ("Memory of the PC" in agents/README.md).
[ -n "${WARLORDS_RAM_HELD:-}" ] || exec "$here/../../agents/with-ram.py" "${WARLORDS_RAM:-$job}" -- "$here/$(basename "$0")" "$@"
"$engine/Engine/Build/BatchFiles/Linux/Build.sh" WarlordsSpikeEditor Linux Development "$project" -waitmutex | tail -25
log="$(mktemp)"
"$engine/Engine/Binaries/Linux/UnrealEditor-Cmd" "$project" -nullrhi -unattended -nosplash -nosound \
  -ExecCmds="Automation RunTests ${1:-Warlords}; Quit" -stdout > "$log" 2>&1 || true
grep -E "LogAutomationController: .*(Error|Expected|Result=)|No automation tests" "$log" | cut -c1-220 || true
grep -qE "TEST COMPLETE. EXIT CODE" "$log" || echo "the engine stopped before the tests were over"
grep -q "Result={Success}" "$log" && grep -q "TEST COMPLETE. EXIT CODE: 0" "$log" && ! grep -qE "Result=\{(Fail|Error)" "$log" || { echo "FAILED; log: $log"; exit 1; }
echo "tests passed"
