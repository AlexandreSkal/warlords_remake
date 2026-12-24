---
id: T234
title: Shrine and Mausoleum in Common, with the art flow
status: done
implementer: claude
reviewer: claude
branch: claude/T234-quest-buildings
depends_on: [T231, T233]
area: [hub, art, docs]
scope: [hub/**, art/pipeline/README.md, PROGRESS.md, tasks/T234-quest-buildings.md]
validation: [unit, e2e]
critics: []
max_attempts: 2
attempts: 1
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

- [x] Tests failed before the change and pass after it.
- [x] Both are in Common, and the orders of a run say what they are.

## Implementer report

- `server/catalog.js`: one table for what is found on the map (mines, quest
  buildings), tier `Q` for the two new ones; `neutralNotes` in `art-flow.js`.
- Also fixed: an open art page kept the art it was loaded with, so when a new
  version came without a run seen as working, the Flow panel broke in silence and
  its buttons did not come until a reload (`flow-panel.js`). This, not the 10 s
  poll as noted in T194 and T229, made `flow.spec.js` fail now and then.
- Each new test failed before its change. After: 252 unit, 195 e2e pass, and
  `flow.spec.js` five times in a row.
- Choice of ours, WBC2 does not say: the stages of a quest building are ruin, half
  restored, finished, and it has no team colour.
- No run was started with a real Claude. No independent reviewer ran.
