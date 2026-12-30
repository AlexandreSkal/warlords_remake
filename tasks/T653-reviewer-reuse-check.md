---
id: T653
title: The reviewer checks what can be reused before anything is paid
status: review
implementer: claude
reviewer: claude
branch: claude/T653-reviewer-reuse-check
depends_on: [T645, T650]
area: [hub, art]
scope: [hub/server/auto-run.js, hub/server/shared-parts.js, hub/server/art-cli.js, hub/public/components/runs.js, hub/test/auto-run.test.js, .claude/agents/art-reviewer.md, agents/profiles/claude-manual.md, art/pipeline/README.md, PROGRESS.md, tasks/T653-reviewer-reuse-check.md]
validation: [unit, e2e]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner (chat, 2026-12-29): the reviewer of "Do everything" checks whether something made already can be used, for example a horse, a
sword or a spear, to save on that step.

## Context

`shared-parts.json` (T645) lists bodies, mounts and machines shared on purpose, but no loose weapons or shields.

## Acceptance checks

- [x] `art-cli.js parts <word>` finds the models of every unit, without failed ones.
- [x] The orders ask for the check only while views or 3D are left.
- [ ] A real run reuses a part (needs the owner to press the button).

## Implementer report

The new assertions failed first (no command `parts`, no check in the orders), then passed. Results of the suites are in the merge.

## Review

No independent critic ran.
