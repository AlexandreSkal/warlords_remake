---
id: T036
title: Usage guard (stop agents at 60%)
status: done
implementer: claude
reviewer: codex
branch: claude/T036-usage-guard
depends_on: []
area: [agents]
scope: [agents/runner/**, agents/README.md]
validation: [unit]
critics: [critic-security]
max_attempts: 2
attempts: 0
needs_owner_approval: false
---

## Goal

Owner request, 2026-12-14: keep working on the tasks, but stop when usage
reaches 60%. `agents/runner/usage_guard.py` wraps every Codex run and every
critic run. T010 uses it too.

## Rules

- Stops when any window of either agent reaches the limit (Codex 5h and
  week, Claude session and week). Default limit 60.
- Checks before starting and every 60 s; at the limit it ends the command
  with its child processes and exits 75. Partial work stays in the worktree.
- Unknown usage does not start a run; three unknown checks in a row stop it.
- Spends no tokens and opens no credential files.

## Report

`python -m unittest` in `agents/runner`: 14 pass on Windows and pc-gamer.

Codex review, 2026-12-14: request changes; fixed by the implementer: the
command line splits at `--`; a `/usage` that ran as a prompt is rejected;
only `limit_id: codex` readings with both windows count; the exit code is
kept when the command ends during a check; checks start every 60 s. The
fixes were not reviewed again.

Known gap for T010: on Linux a grandchild that starts its own session
escapes the process-group kill. Use a systemd scope there. The guard also
needs Codex signed in on pc-gamer (T009), or it refuses to start.
