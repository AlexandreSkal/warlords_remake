#!/usr/bin/env bash
# Run the Codex coordinator once under the 60% usage guard (profile-2).
# Started by the Windows scheduled task "Warlords Codex coordinator".
repo="$(cd "$(dirname "$0")/../.." && pwd)"
logs="$repo/agents/runner/logs"
lock="$logs/coordinator.lock"
mkdir -p "$logs"
if ! mkdir "$lock" 2>/dev/null; then
  if [ -n "$(find "$lock" -maxdepth 0 -mmin -360)" ]; then echo "already running"; exit 0; fi
  rm -rf "$lock" && mkdir "$lock" || exit 1
fi
trap 'rm -rf "$lock"' EXIT
log="$logs/coordinator-$(date +%Y%m%d-%H%M).log"
cd "$repo" && git pull -q --ff-only >>"$log" 2>&1
python "$repo/agents/runner/usage_guard.py" run --agents codex --limit 60 -- \
  codex exec --dangerously-bypass-approvals-and-sandbox -C "$repo" \
  -o "$logs/coordinator-last.txt" - <"$repo/agents/runner/coordinator-prompt.md" >>"$log" 2>&1
code=$?
echo "exit $code $(date '+%F %T')" >>"$log"
exit $code
