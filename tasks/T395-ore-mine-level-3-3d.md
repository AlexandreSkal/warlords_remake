---
id: T395
title: Ore Mine, level 3, in 3D: high detail, light and the two stages
status: review
implementer: claude
reviewer: claude
branch: claude/T395-ore-mine-level-3-3d
depends_on: [T360, T390]
area: [art]
scope: [content/art/common/ore-mine/**, art/models/common/ore-mine/**, tasks/T395-ore-mine-level-3-3d.md, tasks/T390-ore-mine-level-3-sides.md, PROGRESS.md]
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
- [x] `verify.py <out> level-3` passes: limits, one picture set, walls line up, inside the 12 m of the place.
- [x] Stages look like the approved concepts of the stages.
- [x] The scripts still make level 1 as before.
- [x] Everything in the Hub as review.
- [ ] The owner accepts them.

## Implementer report

- Change from the request: `model/level-3` is not from Tripo, and Tripo was not run. It is the solid behind the approved
  sides, as the owner accepted for level 1 (T360).
- Light 14,194, ruin 14,907, half restored 11,119 triangles (limit 15,000); two materials, one picture set. High 436,502.
- To stay in the limit round things have fewer sides than at level 1, the rivets of the hoods are left out and the ruin
  has fewer small crumbs than its approved picture.
- No flames in the models: they are an effect for the game. Only the battle picture of the light model shows them.
- `make_mine.py -- <out> shape` for level 1 gives the triangles it had (9,240, 13,429 and 9,252; the report of T360 has
  13,430 and 9,248); level 1 was not baked again.
- `pieces` now skips light pieces that were left out, and runs for both levels: the start of the return animation.
- Not seen in Unreal.

## Review

Self-review by Claude; no independent reviewer ran.
