---
id: T231
title: The four mines in Common, with the art flow
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T231-common-mines
depends_on: [T229]
area: [hub, art, docs]
scope: [hub/**, art/pipeline/README.md, PROGRESS.md, tasks/T231-common-mines.md]
validation: [unit, e2e]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
---

## Goal

Owner (2026-12-24): Common has the temples, but the gold, stone, metal and
crystal mines are nowhere, so their art cannot be started. Show them there and
let the whole flow run for them.

## Context

- `buildings.json` has `BRG`, `BRS`, `BRM`, `BRC`, levels 0 to 2, without races
  or recruits, so the catalog leaves them out.
- WBC2 mines are converted, never built. A razed one rebuilds itself in 240 s
  (`reverse-engineering/notes/gameplay.md`): that is what the construction
  stages and the construction animation of the flow show for a mine.

## Requirements

1. Common lists each mine once, with its three levels and what it gives.
2. Its page and Flow start the three concepts, as for any building.
3. The orders say that it is neutral, and what the stages mean for a mine.

## Acceptance checks

- [ ] Tests failed before the change and pass after it.
