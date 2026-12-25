---
id: T405
title: Quarry, level 3, in 3D: high detail, light and the two stages
status: review
implementer: claude
reviewer: claude
branch: claude/T405-quarry-level-3-3d
depends_on: [T363, T399]
area: [art]
scope: [content/art/common/quarry/**, art/models/common/quarry/**, tasks/T405-quarry-level-3-3d.md, tasks/T399-quarry-level-3-sides.md, PROGRESS.md]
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
half restored quarry cut from the light one (`model/level-3-stage-1`, `model/level-3-stage-2`).

## Acceptance checks

- [x] High detail model compared with the approved sides.
- [x] `verify.py <out> level-3` passes: limits, one picture set, unchanged rock in place, inside the 12 m of the place.
- [x] Stages look like the approved concepts of the stages.
- [x] The scripts still make level 1 as before.
- [x] Everything in the Hub as review.
- [ ] The owner accepts them.

## Implementer report

- Change from the request: `model/level-3` is not from Tripo, and Tripo was not run. It is the solid behind the approved
  sides, as the owner accepted for level 1 (T363).
- Light 13,691, ruin 14,763, half restored 13,519 triangles (limit 15,000); two materials, one picture set. High 1,700,515.
- To stay in the limit, hill, boulders, slabs, wheels and kegs have fewer triangles than at level 1.
- Up close the stages show thin dark cracks where the patch of the brow meets the unchanged rock; not seen from the game camera.
- `make_mine.py -- <work> <out> shape` for level 1 gives the triangles it had (12,078, 13,894, 12,820); level 1 was not baked again.
- `pieces` refuses level 3: the return animation has to learn three carts. Not seen in Unreal.

## Review

Self-review by Claude; no independent reviewer ran.
