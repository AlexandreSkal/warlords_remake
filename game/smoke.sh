#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
test -f project.godot || { echo "Missing Godot project"; exit 1; }
log=$(mktemp)
trap 'rm -f "$log"' EXIT
godot --headless --import 2>&1 | tee "$log"
godot --headless --quit-after 3 2>&1 | tee -a "$log"
! grep -E 'ERROR:|SCRIPT ERROR:' "$log"
