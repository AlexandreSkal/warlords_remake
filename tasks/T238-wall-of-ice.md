---
id: T238
title: Wall of Ice in Common, with the art flow
status: done
implementer: claude
reviewer: claude
branch: claude/T238-wall-of-ice
depends_on: [T237]
area: [hub, art, docs]
scope: [hub/**, art/pipeline/README.md, PROGRESS.md, tasks/T238-wall-of-ice.md]
validation: [unit, e2e]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: false
---

## Goal

Owner (2026-12-24): put the Wall of Ice in Common too.

## Context

- `BWIC`, 3x2, no race. Manual: a basic wall section that can only be summoned
  by magic; the Ice spell gives one for 10, 20 or 30 minutes.

## Acceptance checks

- [x] Tests failed before the change and pass after it.
- [x] It is in Common, and the orders of a run say what it is.

## Implementer report

- One more entry in `places` (`server/catalog.js`), tier `S`, and in
  `specialNotes` (`art-flow.js`).
- Choice of ours, WBC2 does not say: the stages are first ice, half grown,
  finished, and the growth runs backwards when the magic ends.
- Both unit tests failed before the change. After: 255 unit, 196 e2e pass.
- No run was started with a real Claude. No independent reviewer ran.
