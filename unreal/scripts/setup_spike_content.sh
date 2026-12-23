#!/usr/bin/env bash
# Copy the engine's Third Person template content into the spike project.
# The content is engine-owned and binary, so it is copied, not versioned.
set -euo pipefail
engine="${UE_ROOT:-$HOME/UnrealEngine/UE_5.9}"
project="$(cd "$(dirname "$0")/../WarlordsSpike" && pwd)"
res="$engine/Templates/TemplateResources/High"
tpl="$engine/Templates/TP_ThirdPersonBP/Content"
mkdir -p "$project/Content"
for pack in Characters Input LevelPrototyping; do
  cp -rn "$res/$pack/Content/." "$project/Content/$pack/"
done
cp -rn "$tpl/." "$project/Content/"
cp -n "$engine/Templates/TP_ThirdPersonBP/Config/DefaultInput.ini" "$project/Config/DefaultInput.ini"
# Engine template files are read-only; the project must be able to save them.
chmod -R u+w "$project/Content" "$project/Config"
echo "Template content in $project/Content"
