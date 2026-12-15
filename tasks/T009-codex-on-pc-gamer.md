---
id: T009
title: Run Codex on pc-gamer
status: done
implementer: codex
reviewer: codex
branch: codex/T009-codex-on-pc-gamer
depends_on: []
area: [infra]
scope: [AGENTS.md, agents/profiles/**]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Codex runs on `pc-gamer` so the task runner works without the Windows
machine.

## Done

- 2026-12-08: `@openai/codex` 0.174.0 installed with npm into `~/.local`
  (no sudo).

## Verification

- On pc-gamer, `codex login status` returned `Logged in using ChatGPT`.
- A read-only `codex exec` in the task worktree returned the requested
  `WARLORDS_CODEX_OK` marker.
- The active profile's existing Windows schedule is separate from CLI
  availability. The standalone runner task T010 was retired by the owner.
