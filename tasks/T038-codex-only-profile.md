---
id: T038
title: Codex-only profile and scheduled coordinator
status: done
implementer: claude
reviewer: codex
branch: claude/T038-codex-only
depends_on: [T036]
area: [infra]
scope: [AGENTS.md, PROGRESS.md, agents/**, tasks/**, .agents/skills/tdd/**]
validation: [unit]
critics: [critic-security]
max_attempts: 1
attempts: 0
needs_owner_approval: false
---

## Goal

Owner request, 2026-12-14: Warlords uses only Codex (GPT), so Claude
usage stays free. Remove the repo copy of the `tdd` skill (the user-level
`home-repo-tdd` replaces it) and automate the task flow with Codex.

## Report

- `agents/profiles/profile-2.md` is active in `AGENTS.md`.
- `agents/runner/coordinator-prompt.md`: the procedure Codex follows.
- `agents/runner/codex-coordinator.sh`: one run under
  `usage_guard.py run --agents codex --limit 60`, with a lock and logs in
  `agents/runner/logs/` (gitignored). Codex runs without its sandbox
  because it commits, pushes and uses SSH.
- `usage_guard.py --agents codex`: never starts Claude. 18 unit tests pass.
- Open tasks switched to `reviewer: codex`.
- The coordinator was not run end to end: Codex was at 100% of its 5h
  window when this was set up.
