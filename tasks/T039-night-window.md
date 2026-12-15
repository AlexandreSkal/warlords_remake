---
id: T039
title: Night window for the Codex coordinator
status: done
implementer: claude
reviewer: codex
branch: claude/T039-night-window
depends_on: [T038]
area: [infra]
scope: [agents/**, PROGRESS.md, tasks/T039-night-window.md]
validation: [unit, manual]
critics: [critic-security]
max_attempts: 1
attempts: 0
needs_owner_approval: false
---

## Goal

Owner, 2026-12-14: Codex may use up to 100% of its limit and wait for the
reset, but all runs end at 05:00 every day, so Codex has reset when the
owner starts work.

## Report

- `usage_guard.py --stop-at HH:MM` ends the command at the next time of
  day; 21 unit tests pass.
- `codex-coordinator.sh`: limit 100, stop at 05:00, refuses to start
  between 05:00 and 18:00 (a missed run that starts late does not run all
  day).
- Scheduled task: daily at 18:00, repeated hourly for 11 hours.
