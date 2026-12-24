---
id: T178
title: Closed woods, better trees and steady tree shadows
status: review
implementer: claude
reviewer: claude
branch: claude/T178-dense-forests
depends_on: [T146, T170]
area: [art, gameplay]
scope: [unreal/**, tasks/T178-dense-forests.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Play L_TerrainLook in the primary checkout and say if the woods and shadows are right
---

## Goal

Owner: a better tree model; places with trees apart as today and others that
look like a closed forest, as in Age of Empires; tree shadows that behave when
the camera goes from the bottom to the top of the map.

## Acceptance checks

- [x] Closed woods and open groves, with irregular outlines.
- [x] No trunk of a closed wood can be walked through; the four far zones stay
      reachable; an order into a wood stops at its edge (`check_move.py`).
- [x] Shadows during a camera move match a full redraw.
- [x] Automation tests and `check_crowd.py` pass.
- [ ] The owner approves.

## Implementer report

- `check_move.py` failed first (2149 of 2149 trunks open, a unit reached the
  middle of the forest), then passed: 0 trunks, 16 units stop 20 to 22 m from it.
- Shadows wrong while moving: 11 to 13% of the picture before, 0.1 to 0.3% after.
- Tests: 9 of 9. Crowd: 98 of 100 arrive, as in T170.
- Frame time 11.2 ms at the start view, 14.4 ms wide over the woods, machine free.
- Also fixed: "select all on screen" picked nobody since the units are drawn on
  the GPU (T151); `URTSUnitRenderer::MarkSeen`. No automation test of its own;
  `check_move.py` depends on it.
- Second round: six trees of the three Quixel Megaplants packs the owner
  downloaded (pine, beech saplings, cherry), 204 placed. The woods themselves did not
  change. `check_move.py` passes again. Frame time with another editor open:
  14.2 ms at the start view, 13.3 ms at the lake, 14.7 ms wide.

- 2026-12-24: the owner missed the woods in the game: this branch had never
  been merged and the Citadel (T199) went to main on the old map. Merged with
  main and the map rebuilt with both. 10 of 10 tests; `check_move.py` (now 60 s,
  the infantry is slower), `check_test_keys.py` and `check_building.py` pass;
  the nearest tree is 16 m from the middle of the Citadel.

## Review

(Owner's test pending.)
