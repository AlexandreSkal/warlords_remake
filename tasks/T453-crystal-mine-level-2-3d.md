---
id: T453
title: Crystal Mine, level 2, in 3D: high detail, light and the two stages
status: review
implementer: claude
reviewer: claude
branch: claude/T453-crystal-mine-level-2-3d
depends_on: [T406, T445]
area: [art]
scope: [content/art/common/crystal-mine/**, art/models/common/crystal-mine/**, tasks/T453-crystal-mine-level-2-3d.md, tasks/T445-crystal-mine-level-2-sides.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the four models of the Crystal Mine, level 2, in the Hub and approve them or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-26): from the approved sides of level 2 (`BRC1`), the high detail model in
Tripo (`model/level-2`), the light one within the building standard (`model/level-2-light`), and the ruin and the
half restored mine cut from the light one (`model/level-2-stage-1`, `model/level-2-stage-2`).

## Acceptance checks

- [x] High detail model compared with the approved sides.
- [x] `verify.py <out> level-2` passes: limits, one picture set, pieces line up, inside the 12 m of the place.
- [x] Stages look like the approved concepts of the stages.
- [x] The scripts still make levels 1 and 3 as before.
- [x] Everything in the Hub as review.
- [ ] The owner accepts them.

## Implementer report

- Change from the request: `model/level-2` is not from Tripo. Its file server still answers 403 to a download (tried once with an
  export that exists), so nothing was generated and no credits were spent. It is the solid behind the approved sides, as the
  owner accepted for levels 1 and 3 (T357, T406).
- Light 13,530, ruin 14,061, half restored 12,427 triangles (limit 15,000); two materials, one picture set of 4096 px. High 1,225,725.
- `verify.py <out> level-2` passes. Sizes: finished 8.6 x 9.7 m, 9.4 m high; ruin 8.8 x 10.1 m, 3.1 m; half restored 10.7 x 9.7 m, 5.2 m.
- `shape` gives levels 1 and 3 the triangles they had (11,458, 11,743, 11,011 and 14,232, 14,799, 11,165); not baked again.
- The loads of the carts look a little darker between the pieces than in the high model, as at level 3.
- In the battle picture of the ruin the flat cut of one orange stump mirrors the sun as a white spot; at level 1 the return
  animation took that away by turning the normals of the cuts (T374). To do for this level in the same step.
- Nothing here touches level 3. Not seen in Unreal; `pieces` was not run.
- Next stage: `coming_back_level.py` expects the red cart of level 3.

## Review

Self-review by Claude; no independent reviewer ran.
