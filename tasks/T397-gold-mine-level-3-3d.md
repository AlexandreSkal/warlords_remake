---
id: T397
title: Gold Mine, level 3, in 3D: high detail, light and the two stages
status: review
implementer: claude
reviewer: claude
branch: claude/T397-gold-mine-level-3-3d
depends_on: [T347, T391]
area: [art]
scope: [content/art/common/gold-mine/**, art/models/common/gold-mine/**, art/models/common/light_solid.py, art/concepts/common/gold-mine/stages_level.py, tasks/T397-gold-mine-level-3-3d.md, tasks/T391-gold-mine-level-3-sides.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/level-3, level-3-light, level-3-stage-1 and level-3-stage-2 in the Hub; accept them or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-25): from the approved sides of level 3, the high detail model in
Tripo (`model/level-3`), the light one within the building standard (`model/level-3-light`), and the ruin and
the half restored mine cut from the light one (`model/level-3-stage-1`, `model/level-3-stage-2`).

## Acceptance checks

- [x] High detail model compared with the approved sides.
- [x] `verify.py <out> level-3` passes: limits, one picture set, feet and pieces line up.
- [x] Stages look like the approved concepts of the stages.
- [x] The scripts still make level 1 as before.
- [x] Everything in the Hub as review.
- [ ] The owner accepts them.

## Implementer report

- Change from the request: `model/level-3` is not from Tripo. Its site still answers 403 to a download (tried once with the
  model of T347, the way its guide gives), so Tripo was not run and no credits were spent. It is the solid behind the
  approved sides, as the owner accepted for level 1.
- Light 14,980, ruin 13,283, half restored 12,114 triangles (limit 15,000); two materials, one picture set of 4096 px,
  107 px a metre (153 at level 1). High 1,185,986. Only 20 triangles are left in the finished mine.
- To stay in the limit: drums of 36 sides, a coil of 12, fewer loose stones, less falling earth, less gold in the carts.
- The posts are two timbers in every light stage, joined inside the middle deck, for the return animation.
- Fixed on the way: the rope ended 7 cm above the bucket, because the small ring between them is left out.
- `make_mine.py -- <textures> <out> shape` gives level 1 the triangles it had (12,451, 11,170, 10,904); level 1 was not baked again.
- The ruin reaches 12.6 m, over the 12 m of its place, as in the approved picture: look at the edges in Unreal.
- Not seen in Unreal.

## Review

Self-review by Claude; no independent reviewer ran.
