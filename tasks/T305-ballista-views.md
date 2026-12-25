---
id: T305
title: Dwarf Ballista parts and views
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T305-ballista-views
depends_on: [T301]
area: [art]
scope: [content/art/dwarves/ballista/**, art/concepts/dwarves/ballista/**, tasks/T305-ballista-views.md, tasks/T301-ballista-concept.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Owner request from the Hub Flow (2026-12-24): from `concept/character` v001
(VA02), the body without gear, each piece alone and four sides of each. Steps
`gear` and `views`. A machine has no T-pose: it is split in moving parts
(`art/pipeline/README.md`, section 2).

## Acceptance checks

- [ ] `concept/body` (carriage) and the pieces `stock`, `bow`, `winch`, `wheel`,
      `bolt`, 2048 px, strict front.
- [ ] Four sides of each in `views/`; `check_views.py` finds that they match.
- [ ] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts them; then mark `gear` and `views`.

## Implementer report

## Review

Self-review by Claude; no independent reviewer ran.
