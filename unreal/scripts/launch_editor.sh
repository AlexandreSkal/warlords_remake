#!/usr/bin/env bash
# launch_editor.sh [map], as /Game/Warlords/Maps/L_QuietTrees
# Open the spike project in the editor on the desktop session and wait for
# Unreal MCP. The editor cannot bind port 8000 while sockets of a previous
# editor linger on it, so wait for the port to be fully free first.
set -euo pipefail
engine="${UE_ROOT:-$HOME/UnrealEngine/UE_5.9}"
project="$(cd "$(dirname "$0")/../WarlordsSpike" && pwd)/WarlordsSpike.uproject"
log="${UE_EDITOR_LOG:-/tmp/claude-1000/ue_editor.log}"
if pgrep -x UnrealEditor >/dev/null; then echo "editor already running"; exit 1; fi
for _ in $(seq 1 60); do
  # Count sockets on the port; grep -q would end the pipe early and, with
  # pipefail, make the test fail as if the port were free.
  [ "$(ss -Htan '( sport = :8000 )' | wc -l)" -eq 0 ] && break
  sleep 2
done
export DISPLAY="${DISPLAY:-:0}" WAYLAND_DISPLAY="${WAYLAND_DISPLAY:-wayland-1}" XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-/run/user/$(id -u)}"
[ -n "${XAUTHORITY:-}" ] || export XAUTHORITY="$(ls /run/user/$(id -u)/xauth_* 2>/dev/null | head -1)"
mkdir -p "$(dirname "$log")"
nohup "$engine/Engine/Binaries/Linux/UnrealEditor" "$project" ${1:+"$1"} -vulkan > "$log" 2>&1 &
start=$(date +%s)
for _ in $(seq 1 150); do
  sleep 4
  if grep -q 'MCP server listener could not start' "$log"; then echo "MCP failed to bind; see $log"; exit 2; fi
  ss -ltn | grep -q '127.0.0.1:8000' && { echo "editor up, MCP ready after $(( $(date +%s) - start ))s"; exit 0; }
done
echo "timed out waiting for MCP"; exit 3
