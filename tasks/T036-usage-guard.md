---
id: T036
title: Usage guard (stop agents at 60%)
status: review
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

`python -m unittest` in `agents/runner`: 11 pass on Windows. Not yet run
on pc-gamer (offline on 2026-12-14).
