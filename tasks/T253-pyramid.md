---
id: T253
title: Pyramid in Common, with the art flow
status: done
implementer: claude
reviewer: claude
branch: claude/T253-pyramid
depends_on: [T240]
area: [hub, art, docs, reverse-engineering]
scope: [hub/**, reverse-engineering/**, art/pipeline/README.md, PROGRESS.md, tasks/T253-pyramid.md]
validation: [unit, e2e]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: false
---

## Goal

Owner (2026-12-24): put the Pyramid in Common too.

## Context

- `BZPY`, "Pyramid (Ruin)", 12x11, an old 1700-byte record like those of T240.
- Under Quests in `Building.cfg`, but with no quest in `Quest.cfg`; the manual
  names only the Shrine and the Mausoleum. It stands in two scenarios.

## Acceptance checks

- [x] Tests failed before the change and pass after it.
- [x] The 191 records we had did not change.
- [x] It is in Common, and the orders of a run say what it is.

## Implementer report

- Read by `parse_buildings.py`, listed with the quest buildings under the name
  "Pyramid", with a note that it gives no quest.
- Choice of ours, WBC2 does not say: ruin, half restored, finished, as for the
  other quest buildings, and no team colour.
- After: 5 parser tests; 259 unit and 197 e2e pass.
- No run was started with a real Claude. No independent reviewer ran.
