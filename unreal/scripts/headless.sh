#!/usr/bin/env bash
# Run editor scripts without a window and without the MCP port, so an editor
# the owner has open is left alone.
#   headless.sh "scripts/ue/a.py" "scripts/ue/b.py --flag"
# UE_ARGS adds arguments for the editor, as -EnablePlugins=Name.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
engine="${UE_ROOT:-$HOME/UnrealEngine/UE_5.9}"
# Waits for free memory first, 75 when there is none ("Memory of the PC" in agents/README.md).
[ -n "${WARLORDS_RAM_HELD:-}" ] || exec "$here/../../agents/with-ram.py" "${WARLORDS_RAM:-unreal}" -- "$here/$(basename "$0")" "$@"
log="${UE_LOG:-/tmp/claude-1000/ue_headless.log}"
UE_STEPS=""
for s in "$@"; do read -r f rest <<<"$s"; UE_STEPS+="$(realpath "$f") $rest"$'\n'; done
export UE_STEPS
"$engine/Engine/Binaries/Linux/UnrealEditor" "$here/../WarlordsSpike/WarlordsSpike.uproject" \
  -vulkan -RenderOffscreen -unattended -nosplash -nosound ${UE_ARGS:-} -ExecCmds="py $here/ue/headless_steps.py" > "$log" 2>&1 || true
grep -aE 'LogPython|Failed to compile Material|LogMaterial.*(Error|error)|Shader.*error|^  File |^[A-Za-z]*Error:' "$log" |
  grep -avE 'start-up script|Python Content Module|test runner|registering <class' | sed 's/^\[[^]]*\]\[[^]]*\]//' | tail -60
grep -q 'HEADLESS DONE' "$log"
