#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
# Exercise missing binaries in an isolated checkout of the project files.
sandbox=$(mktemp -d)
trap 'rm -rf "$sandbox"' EXIT
mkdir "$sandbox/game"
cp game/*.sh "$sandbox/game/"
if bash "$sandbox/game/verify.sh" --check-only >"$sandbox/log" 2>&1; then
    echo "Missing extension was accepted"
    exit 1
fi
grep -F 'Missing game/bin/libwarlords.so' "$sandbox/log" || { cat "$sandbox/log"; exit 1; }
game/verify.sh
cmp content/prototype/scene.json game/bin/scene.json
