---
id: T406
title: Crystal Mine, level 3, in 3D: high detail, light and the two stages
status: review
implementer: claude
reviewer: claude
branch: claude/T406-crystal-mine-level-3-3d
depends_on: [T357, T400]
area: [art]
scope: [content/art/common/crystal-mine/**, art/models/common/crystal-mine/**, art/models/common/light_set.py, tasks/T406-crystal-mine-level-3-3d.md, tasks/T400-crystal-mine-level-3-sides.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/level-3, level-3-light, level-3-stage-1 and level-3-stage-2 in the Hub; accept them or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-25): from the approved sides of level 3, the high detail model
(`model/level-3`), the light one within the building standard (`model/level-3-light`), and the ruin and the
half restored mine cut from the light one (`model/level-3-stage-1`, `model/level-3-stage-2`).

## Acceptance checks

- [x] High detail model compared with the approved sides.
- [x] `verify.py <out> level-3` passes: limits, one picture set, pieces line up, inside the 12 m of the place.
- [x] Stages look like the approved concepts of the stages.
- [x] The scripts still make level 1 as before.
- [x] Everything in the Hub as review.
- [ ] The owner accepts them.

## Implementer report

- Change from the request: `model/level-3` is not from Tripo, and Tripo was not run. It is the solid behind the approved
  sides, as the owner accepted for level 1 (T357).
- Light 14,232, ruin 14,799, half restored 11,165 triangles (limit 15,000); two materials, one picture set. High 1,386,301.
- To stay in the limit rocks, wheels and barrels are a little simpler than at level 1; the loads of the carts look
  darker between the pieces than in the high model.
- Level 1: `shape` gives the triangles it had (11,458, 11,743, 11,011); it was not baked again.
- The first bake came out empty because `/tmp` was full; `light_set.py` now stops when a picture is empty.
- Not seen in Unreal; `pieces` was not run for level 3.

## Review

Self-review by Claude; no independent reviewer ran.
