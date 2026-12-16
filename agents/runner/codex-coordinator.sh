#!/usr/bin/env bash
# Run the Codex coordinator once (profile-2). Started hourly from 18:25 to
# 04:25 by the systemd user timer warlords-codex. Runs only on runner_host, where
# the worktrees, Godot and the game data are, so that the older Windows scheduled
# task cannot start a second coordinator. Runs only in the night window, ends
# every day at 05:00 so the Codex 5h window has reset by the morning, and stops
# at 100% of the Codex limit.
runner_host=asantos-pc
start_hour=18
stop_at=05:00
repo="$(cd "$(dirname "$0")/../.." && pwd)"
logs="$repo/agents/runner/logs"
lock="$logs/coordinator.lock"
mkdir -p "$logs"
if [ "$(hostname)" != "$runner_host" ]; then echo "not the runner host"; exit 0; fi
hour=$((10#$(date +%H)))
if [ "$hour" -ge "${stop_at%%:*}" ] && [ "$hour" -lt "$start_hour" ]; then echo "outside the night window"; exit 0; fi
if ! mkdir "$lock" 2>/dev/null; then
  if [ -n "$(find "$lock" -maxdepth 0 -mmin -360)" ]; then echo "already running"; exit 0; fi
  rm -rf "$lock" && mkdir "$lock" || exit 1
fi
trap 'rm -rf "$lock"' EXIT
log="$logs/coordinator-$(date +%Y%m%d-%H%M).log"
cd "$repo" && git pull -q --ff-only >>"$log" 2>&1
python "$repo/agents/runner/usage_guard.py" run --agents codex --limit 100 --stop-at "$stop_at" -- \
  codex exec --dangerously-bypass-approvals-and-sandbox -C "$repo" \
  -o "$logs/coordinator-last.txt" - <"$repo/agents/runner/coordinator-prompt.md" >>"$log" 2>&1
code=$?
echo "exit $code $(date '+%F %T')" >>"$log"
exit $code
