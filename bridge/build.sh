#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
sdk=${GODOT_CPP:-$HOME/.local/opt/warlords/godot-cpp}
revision=e83fd0904c13356ed1d4c3d09f8bb9132bdc6b77
if [[ ! -d "$sdk" ]]; then
    git clone --depth 1 --branch godot-4.5-stable https://github.com/godotengine/godot-cpp.git "$sdk"
fi
[[ $(git -C "$sdk" rev-parse HEAD) == "$revision" ]] || { echo "Expected godot-cpp $revision" >&2; exit 1; }
scons -C "$sdk" -j"${JOBS:-8}" build_profile="$PWD/bridge/profile.json" target=template_debug
mkdir -p game/bin
g++ -std=c++20 -O2 -fPIC -shared -Wl,-z,defs -I"$sdk/include" -I"$sdk/gen/include" \
    -I"$sdk/gdextension" -Isimulation bridge/extension.cpp \
    "$sdk/bin/libgodot-cpp.linux.template_debug.x86_64.a" -ljsoncpp -o game/bin/libwarlords.so
cp content/prototype/scene.json game/bin/
# The match reads unit and mechanic values from these at every reset (T101).
rm -rf game/bin/content
mkdir -p game/bin/content/balance
cp -r content/balance/units game/bin/content/balance/
cp -r content/mechanics game/bin/content/
# The game warns when these inputs change after this build (game/build_check.gd).
find bridge -maxdepth 1 -type f > game/bin/build.inputs
ls simulation/*.hpp content/balance/units/*.json content/mechanics/*.json content/prototype/scene.json >> game/bin/build.inputs
xargs md5sum < game/bin/build.inputs > game/bin/build.stamp
rm game/bin/build.inputs
# Load the extension before the first editor scan parses native class references.
mkdir -p game/.godot
printf '%s\n' res://warlords.gdextension > game/.godot/extension_list.cfg
