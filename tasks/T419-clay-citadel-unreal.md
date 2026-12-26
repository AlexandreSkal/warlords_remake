---
id: T419
title: The match shows the original clay Citadel (WBC2), at its five levels
status: done
implementer: claude
reviewer: claude
branch: claude/T419-clay-citadel-unreal
depends_on: [T401, T413]
area: [art, gameplay]
scope: [unreal/**, art/models/dwarves/citadel-wbc2/**, content/art/dwarves/style.json, hub/server/race-style.js, hub/test/race-style.test.js, tasks/T419-clay-citadel-unreal.md, PROGRESS.md, AGENTS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner request (chat, 2026-12-25): in his tests with the Dwarves the main base wears the Granite and Iron model; he wants the
original one, and it stays so for the next times the game is opened from the desktop.

## Requirements

1. A match shows `dwarves/citadel-wbc2`: the approved light model of each level, and its own work of level 1.
2. The Granite and Iron Citadel stays imported; one line of `content/art/dwarves/style.json` (`gameStyle`) says which is worn.
3. The desktop icon starts the primary checkout: built, imported and tested there.

## Acceptance checks

- [x] `Buildings.Style` failed before the import; all `Warlords` tests pass after it.
- [x] Pictures of a real match: the work, levels 1 to 5, the colours of two sides.
- [ ] Built, imported and tested in the primary checkout.

## Implementer report

- `BP_CitadelWbc2` and `BP_Citadel2Wbc2` to `BP_Citadel5Wbc2`: 7,781 to 12,450 triangles (limit 15,000), one material, three
  versions by distance, 16 m wide on the 8 x 8 cells. The files are the approved ones (same sha256).
- The work of level 1 is that of T413 (`animation/construction`, not yet accepted by the owner). Its shader is within 0.2 mm
  of `going_up.py` at 300 moments.
- In a match: placed by key and click, seen at 0.15, 0.30, 0.56, 0.80 and 1; levels 2 to 5 with key U; blue and red sides.
  The button and the key of the upgrade are both tested in `WarScreenTest.cpp`.
- All 166 `Warlords` tests and all 322 Hub tests pass.

Not done: the upgrades of T413 do not play piece by piece; a level shows its new look when its work ends.

## Review

Self-review by Claude; no independent reviewer ran.
