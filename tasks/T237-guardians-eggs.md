---
id: T237
title: Guardians in Common and Spider Eggs in Dark Elves, with the art flow
status: done
implementer: claude
reviewer: claude
branch: claude/T237-guardians-eggs
depends_on: [T231, T234]
area: [hub, art, docs]
scope: [hub/**, art/pipeline/README.md, PROGRESS.md, tasks/T237-guardians-eggs.md]
validation: [unit, e2e]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: false
---

## Goal

Owner (2026-12-24): Spider Eggs belong to the Dark Elves; the three guardians
may go in Common. Their art can be started like the mines (T231).

## Context

- `BMEG`: the manual says the Queen Spider lays eggs that hatch into Spiders.
- `BWGC`, `BWGS`, `BWGI`: "Clay/Stone/Iron Golem" in the data, Guardians in the
  manual: summoned or placed on the map, never built, and of no race. The Dark
  Dwarf golems are the units `AAIX` and `AAGX`, made in the Hall of Golems.

## Acceptance checks

- [x] Tests failed before the change and pass after it.
- [x] Each is in its race, and the orders of a run say what it is.

## Implementer report

- `server/catalog.js`: four more entries in the table of buildings nobody builds;
  an entry can name its race and its own name (`Clay Guardian`, not `Clay Golem`).
- `specialNotes` in `art-flow.js` (was `neutralNotes`): orders for both.
- Choice of ours, WBC2 does not say: the stages. Guardian: pedestal, half formed,
  finished. Eggs: just laid, half grown, finished.
- Both new unit tests failed before the change. After: 254 unit, 196 e2e pass.
  Seen with the real data at phone size.
- No run was started with a real Claude. No independent reviewer ran.
