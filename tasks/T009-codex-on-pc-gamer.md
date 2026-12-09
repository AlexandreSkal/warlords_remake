---
id: T009
title: Run Codex on pc-gamer
status: blocked      # waiting for owner login
implementer: claude
reviewer: owner
branch: main
depends_on: []
area: [infra]
scope: [AGENTS.md, agents/profiles/**]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
---

## Goal

Codex runs on `pc-gamer` so the task runner works without the Windows
machine.

## Done

- 2026-12-08: `@openai/codex` 0.174.0 installed with npm into `~/.local`
  (no sudo).

## Waiting on the owner

- Log in once on `pc-gamer`: `ssh pc-gamer`, then `codex login --device-auth`
  and follow the link. Credentials stay in `~/.codex/`, never in the repo.

## After login

1. Check `codex login status` and a dry `codex exec` in a scratch worktree.
2. Update `AGENTS.md` (Tools) and `agents/profiles/profile-1.md`: the
   implementer runs on `pc-gamer`; the Windows clone becomes optional.

## Report
