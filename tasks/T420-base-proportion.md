---
id: T420
title: Buildings and mines in proportion to the units
status: review
implementer: claude
reviewer: claude
branch: claude/T420-base-proportion
depends_on: []
area: [gameplay, data]
scope: [content/mechanics/building-scale.json, content/mechanics/building-grid.json, content/mechanics-map/**, unreal/WarlordsSpike/Source/**, unreal/NOTES.md, art/pipeline/README.md, PROGRESS.md, AGENTS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Play a match and say whether the size of the buildings beside the units is right
---

## Goal

The owner (2026-12-25): bases are far too large beside the units; to see a base the view goes so
far out that the units get tiny. Find a proportion that makes sense, with the population of an army
in mind, and check that units take different amounts of the army limit (a Daemon 4), or build it.

## Context

- The army limit is done already (T254): `UWarBuildings::Army` reads `armyPoints` of every sheet.
  Daemon, Ballista, Catapult 4, Knight 2, Infantry 1, Peasant 1/4; hero 0.
- Measured on the sprites of WBC2: Dwarf Infantry (ADIX) stands about 44 px high, the Citadel (BKD0) is 219 px
  wide. Ours: a dwarf of 1.40 m beside a Citadel of 16 m, which is 18 px at the same scale. So our
  buildings are about 2.4 times as large beside a unit as those of WBC2.
- `War::Cell` (2 m) is also the measure of range, sight and speed, so it stays.

## Requirements

1. The cells of buildings and mines get a measure of their own, one number in `content/`.
2. Footprints (in cells), prices, ranges, sight and speeds stay as they are.
3. Models follow the number at run time: no new exports.
4. What stands in the way is what is seen, for buildings and mines.

## Acceptance checks

- [x] A test that failed before the change and passes after it.
- [x] All `Warlords.Game` tests pass.
- [x] Pictures of a base before and after, same camera.
- [x] A test shows what a Daemon, a Ballista, Infantry and Peasants take of the army limit.

## Implementer report

- `content/mechanics/building-scale.json`: `cell-cm` 125 (was 2 m in code). `War::BuildCell` and `War::ModelScale` read it.
  Placement, footprints, blocking, plots of mines, the grid of the pointer and the fog use the first; models, flags, lamps
  and plain shapes the second. Site animations follow, because their materials turn local moves into the world's.
- Citadel 16 -> 10 m, Armory 12 -> 7.5 m, Tower 6 -> 3.75 m, mine of level 1 10 -> 6.25 m: 39% of the ground.
- The army limit was there already; `Buildings.ArmyPoints` now shows Daemon 4, Ballista 4, Knight 2, Infantry 1, five Peasants 2, hero 0.
- Red first with `cell-cm` 200: `Buildings.Size` failed ("a building cell of 200 cm ... under 2 m"). Tests that had 2 m in
  their places now count cells. `Buildings.Way` also checks that a unit passes a gap of one cell.
- Pictures: `~/Projects/warlords-media/tests/t420/` (`before-after-60m.png`: the same ten buildings and view; `in-match.png`).
- Not changed: how far apart the computer builds (4 to 6 m), the camera limits, the balance of attackers round a smaller wall.

## Review

Own review only; no independent critic ran.
