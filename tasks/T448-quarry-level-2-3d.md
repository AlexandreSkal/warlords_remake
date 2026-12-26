---
id: T448
title: Quarry, level 2, in 3D: high detail, light and the two stages
status: review
implementer: claude
reviewer: claude
branch: claude/T448-quarry-level-2-3d
depends_on: [T405, T438]
area: [art]
scope: [content/art/common/quarry/**, art/models/common/quarry/**, tasks/T448-quarry-level-2-3d.md, tasks/T438-quarry-level-2-sides.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the four models of the Quarry, level 2, in the Hub and approve them or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-26): from the approved sides of level 2 (`BRS1`), the high detail model in
Tripo (`model/level-2`), the light one within the building standard (`model/level-2-light`), and the ruin and the
half restored quarry cut from the light one (`model/level-2-stage-1`, `model/level-2-stage-2`).

## Acceptance checks

- [x] High detail model compared with the approved sides.
- [x] `verify.py <out> level-2` passes: limits, one picture set, unchanged rock in place, inside the 12 m of the place.
- [x] Stages look like the approved concepts of the stages.
- [x] The scripts still make levels 1 and 3 as before.
- [x] Everything in the Hub as review.
- [ ] The owner accepts them.

## Implementer report

- Change from the request: `model/level-2` is not from Tripo, and Tripo was not run or tried. It is the solid behind the approved
  sides (rule T311 of the pipeline), as the owner accepted for levels 1 and 3 (T363, T405).
- Light 13,195, ruin 14,918, half restored 13,646 triangles (limit 15,000); two materials, one picture set of 4096 px. High 1,826,784.
- `verify.py <out> level-2` passes. Sizes: finished 10.1 x 8.2 m, 3.9 m high; ruin 10.9 x 9.2 m, 2.8 m; half restored 10.1 x 8.2 m, 3.4 m.
- `shape` gives levels 1 and 3 the triangles they had (12,078, 13,894, 12,820 and 13,691, 14,763, 13,519); they were not baked again.
- Up close the stages show thin dark slivers where the patch of the brow meets the unchanged rock, as at level 3.
- Nothing here touches level 3. Not seen in Unreal.
- Next stage: `coming_back_level.py` knows three carts only; `make_mine.py ... level-2 pieces` was written but not run.

## Review

Self-review by Claude; no independent reviewer ran.
