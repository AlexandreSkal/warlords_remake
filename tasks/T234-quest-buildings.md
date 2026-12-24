---
id: T234
title: Shrine and Mausoleum in Common, with the art flow
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T234-quest-buildings
depends_on: [T231, T233]
area: [hub, art, docs]
scope: [hub/**, art/pipeline/README.md, PROGRESS.md, tasks/T234-quest-buildings.md]
validation: [unit, e2e]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
---

## Goal

Owner (2026-12-24): put the Shrine and the Mausoleum in Common too, so their
art can be started like the mines (T231).

## Context

- `BMSH` and `BZMA`, one level each, no race and no recruits.
- Manual, pages 35 and 36: heroes receive quests from these two buildings.
  `Building.cfg` lists them under Quests, not as something to build.

## Acceptance checks

- [ ] Tests failed before the change and pass after it.
- [ ] Both are in Common, and the orders of a run say what they are.
