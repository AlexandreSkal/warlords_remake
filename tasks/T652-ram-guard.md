---
id: T652
title: Heavy work on the PC waits until its estimated memory is free
status: review
implementer: claude
reviewer: claude
branch: claude/T652-ram-guard
depends_on: []
area: [infra]
scope: [agents/**, unreal/scripts/*.sh, AGENTS.md, PROGRESS.md, tasks/T652-ram-guard.md]
validation: [unit]
critics: [critic-security]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-29: whoever uses the PC first sees whether the estimated memory is free. If it is, go on; if not, wait or
schedule the work for 20 minutes later.

## Context

Linux killed `UnrealEditor-Cmd` at 22:20, 22:30, 22:35:00 and 22:35:35 that evening, at up to 20.5 GB, with several sessions at work.

## Acceptance checks

- [x] With room the command runs and its exit code comes back; without, it waits, then ends with 75 and runs nothing.
- [x] Two sessions asking at once do not get the same memory; a dead one gives it back.
- [x] Every script that starts Unreal without the owner's window asks first.

## Implementer report

`agents/with-ram.py`, tests in `agents/test_with_ram.py` (11 of 12 failed before the script, all pass now; the Unreal scripts
with an engine that only writes down how it was called). Tried with the real Blender, an empty scene. Not run with the real
Unreal. Blender is started from many places, so there the rule in `AGENTS.md` asks for the command and nothing enforces it. The
estimates of Blender and Unreal are guesses; those of matches, tests and the Citadel come from earlier tasks.

## Review

Reviewed by the implementer only; no independent critic.
