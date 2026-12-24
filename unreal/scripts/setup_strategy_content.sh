#!/usr/bin/env bash
# Copy the engine's Strategy variant (top-down RTS sample: camera, box
# selection, move orders) into the spike project as /Game/Variant_Strategy.
set -euo pipefail
engine="${UE_ROOT:-$HOME/UnrealEngine/UE_5.9}"
project="$(cd "$(dirname "$0")/../WarlordsSpike" && pwd)"
src="$engine/Templates/TemplateResources/Standard/Variant_Strategy"
dst="$project/Content"
mkdir -p "$dst/Variant_Strategy" "$dst/__ExternalActors__/Variant_Strategy" "$dst/__ExternalObjects__/Variant_Strategy"
cp -rn "$src/Content/." "$dst/Variant_Strategy/"
cp -rn "$src/__ExternalActors__/." "$dst/__ExternalActors__/Variant_Strategy/"
cp -rn "$src/__ExternalObjects__/." "$dst/__ExternalObjects__/Variant_Strategy/"
chmod -R u+w "$dst"
echo "Strategy variant in $dst/Variant_Strategy"
