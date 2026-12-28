---
id: T569
title: Placing a building - room for its levels, a see-through model, turns of 45 degrees
status: review
implementer: claude
reviewer: codex
branch: claude/T569-building-placement
depends_on: [T436]
area: [gameplay, data]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/**, unreal/scripts/ue/make_placing.py, content/balance/buildings/dwarves.json, content/mechanics-map/construction.json, unreal/NOTES.md, PROGRESS.md, tasks/**]
validation: [unit, manual]
critics: [critic-gameplay]
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Play a match, place buildings beside a Citadel and turn them with R
---

## Goal

The owner (2026-12-27): a building placed beside the Citadel ran into it as the Citadel went up its levels, so placing must
count with the final size of any building. The building in hand should be seen half transparent on the grid. Turning it
should go by 45 degrees.

## Context

- Measured on the exports: the finished Citadel is 8 x 8 cells in all five levels. What leaves its ground is the work for a
  level (`SM_Citadel<n>Wbc2Raise`): crane and stock, 4 cells to each side and 1 behind. The same for the Eyrie. T436 left it open.
- Cells a shape leaves open (`.`) were free for the next building, though the model stands there too.

## Requirements

1. The whole box of a footprint is closed to other buildings, not only its solid cells. Units still walk the open cells.
2. A building that has levels to come keeps the ground of their works free of buildings (`footprint.room`), whichever of the
   two is placed first. At its last level the ground is given back.
3. The model of the building in hand stands on the grid, see-through, and red where it cannot be built.
4. R turns by 45 degrees; grid, walls, paths, exits and the checks turn with it.

## Acceptance checks

- [x] Tests of the rules, the turn and the see-through model fail before and pass after.
- [x] Every work and model fits its box and room (checked on the meshes).
- [x] Seen in a match.

## Implementer report

- Rules: `FWarPlot` and `FWarBuildingPlan::Plot`; `UWarBuildings::WhyNotPlace`, `Snap`, `Exit`. Data: `over` and `room` in the
  footprints of Citadel, Eyrie, Foundry, Workshop and Brewery, measured on the meshes by the new test `Buildings.Works`.
- Look: `WarBuildingLook::InHand`, `M_Placing` (`unreal/scripts/ue/make_placing.py`); yellow ground in `PaintPlacing`.
- Failed before: `Buildings.Room`, `Buildings.Turn`, `Buildings.Place`, `Hud.Cells`, `Hud.Screen.Radius`. New with the code:
  `Buildings.Works`, `Hud.Screen.InHand`. After: all `Warlords` tests pass, run in parts.
- Two tests failed once because parallel editors wrote the same cache file of the asset registry; run again they pass.
- Seen in a match on L_Match with true clicks and keys: refused in the yellow ground, free, turned by 45 degrees, built so.
- Not done: mines do not count with the works, only with the solid cells as before. The site of a new building may pass its box.

## Review

Self-review by Claude; no independent reviewer ran.
