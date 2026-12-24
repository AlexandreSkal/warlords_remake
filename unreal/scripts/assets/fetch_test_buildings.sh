#!/usr/bin/env bash
# Download the ready-made buildings of the camera test scene (T143), all
# CC0: the Poly Haven "Modular Fort 01" and four medieval houses by
# Daniel74 (https://opengameart.org/content/medieval-house-pack).
# They are stand-ins for scale and never ship. Files go to
# WarlordsSpike/SourceArt/TestBuildings/ (gitignored).
set -euo pipefail
out="$(cd "$(dirname "$0")/../../WarlordsSpike" && pwd)/SourceArt/TestBuildings"
oga=https://opengameart.org/sites/default/files
mkdir -p "$out/fort/textures" "$out/houses"
get() { [ -s "$2" ] || { curl -sSfL "$1" -o "$2.part" && mv "$2.part" "$2"; }; }
pids=()
i=0
for f in 75519_House1Upload_blend 75861_House2_1Upload_blend 75862_House3Upload_blend 75864_House4Upload_blend; do
  i=$((i+1))
  ( get "$oga/$f.zip" "$out/houses/$f.zip"; mkdir -p "$out/houses/$i"; unzip -qo "$out/houses/$f.zip" -d "$out/houses/$i" ) & pids+=($!)
done
while read -r url path; do
  case "$path" in /*|*..*) echo "unsafe path $path"; exit 1;; esac
  get "$url" "$out/fort/$path" & pids+=($!)
done < <(curl -sSf https://api.polyhaven.com/files/modular_fort_01 | python3 -I -c '
import json, sys
f = json.load(sys.stdin)["gltf"]["1k"]["gltf"]
print(f["url"], "fort.gltf")
for path, v in f["include"].items(): print(v["url"], path)')
for p in "${pids[@]}"; do wait "$p"; done
echo "test buildings in $out"
