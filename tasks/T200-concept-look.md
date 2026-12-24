---
id: T200
title: The game with the look of the in-game concept pictures
status: review
implementer: claude
reviewer: claude
branch: claude/T200-concept-look
depends_on: [T146, T177]
area: [art]
scope: [unreal/**, content/art/unreal-units.json, tasks/T200-concept-look.md, PROGRESS.md, AGENTS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Play L_TerrainLook from the T200 worktree, press L and choose a look
---

## Goal

Owner: the in-game concept pictures (Dwarf Runner, Dwarf Crossbow) have a
softer, more muted look than the game. Get the game as close as possible,
beside what exists today and without losing it.

## Acceptance checks

- [x] Today's look stays the default; the level file is not edited.
- [x] The key L switches in Play and comes back to today's light.
- [x] Average saturation closer to the concept's 0.10: from 0.24 to 0.16 (Concept)
      and 0.14 (lighter). Greyer than that turned the units pale.
- [x] Automation tests pass.
- [ ] The owner chooses a look.

## Implementer report

- New: `RTSLook` (two automation tests), `unreal/looks/looks.json`,
  `look_materials.py`, `light_unit_material.py`, `capture_looks.py`.
- Tests: 11 of 11. The tests were written together with the code, not before.
- Look 0 was compared with the build before the change on a patch of ground
  without units: within 1% to 2% in colour.
- Picture: `unreal/captures/t200-looks.jpg`.

## Review

(Owner's choice pending. No independent reviewer ran.)
