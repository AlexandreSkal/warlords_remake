---
id: T243
title: Show every WBC2 level of a building in the Hub
status: done
implementer: claude
reviewer: claude
branch: claude/T243-building-levels
depends_on: [T229]
area: [hub]
scope: [hub/**, PROGRESS.md, tasks/T243-building-levels.md]
validation: [unit, e2e]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on: none
owner_action: none
---

## Goal

Owner (2026-12-24): the Hub shows only Citadel 1; include levels 2 to 5, and the
same for every building that evolves, such as the Eyrie with 1, 2 and 3.

## Acceptance checks

- [x] Every level with picture, cost, hits and link on the building card.
- [x] All levels in the Flow form, on the art page and in Art compare.
- [x] Every level of every building in the real catalog has a picture.

## Implementer report

- The catalog joined the levels and kept only the picture of the first. Each
  level now has `icon` and `hits`; one component draws them.
- Names lose the level: "Citadel", not "Citadel 1".
- Tests written first and seen failing: `catalog.test.js`, `art-compare.test.js`
  and "a building that grows" in `flow-building.spec.js`.
- Our art is still one record per building, not one per level.
- No independent reviewer ran.
