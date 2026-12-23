#!/usr/bin/env bash
# Export the Dwarf Infantry for Unreal into a temporary folder and check the
# files by re-importing them (T134). Needs Blender on PATH.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
out="$(mktemp -d)"
trap 'rm -rf "$out"' EXIT
blender -b --factory-startup --python-exit-code 1 \
  -P "$here/blender/export_dwarf_infantry.py" -- "$out" > "$out/export.log" 2>&1 \
  || { tail -30 "$out/export.log"; echo "FAIL export"; exit 1; }
grep '^EXPORT ' "$out/export.log" || true
blender -b --factory-startup --python-exit-code 1 \
  -P "$here/blender/check_dwarf_export.py" -- "$out" 2>&1 | grep -E '^(PASS|FAIL)|failure|Error'
