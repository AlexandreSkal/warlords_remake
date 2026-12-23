#!/usr/bin/env bash
# Run editor scripts without a window and without the MCP port, so an editor
# the owner has open is left alone.
#   headless.sh "scripts/ue/a.py" "scripts/ue/b.py --flag"
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
engine="${UE_ROOT:-$HOME/UnrealEngine/UE_5.9}"
log="${UE_LOG:-/tmp/claude-1000/ue_headless.log}"
UE_STEPS=""
for s in "$@"; do read -r f rest <<<"$s"; UE_STEPS+="$(realpath "$f") $rest"$'\n'; done
export UE_STEPS
"$engine/Engine/Binaries/Linux/UnrealEditor" "$here/../WarlordsSpike/WarlordsSpike.uproject" \
  -vulkan -RenderOffscreen -unattended -nosplash -nosound -ExecCmds="py $here/ue/headless_steps.py" > "$log" 2>&1 || true
grep -E 'LogPython|LogMaterial.*(Error|error)|Shader.*error' "$log" | sed 's/^\[[^]]*\]\[[^]]*\]//' | tail -60
grep -q 'HEADLESS DONE' "$log"
