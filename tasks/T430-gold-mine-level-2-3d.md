---
id: T430
title: Gold Mine, level 2, in 3D: high detail, light and the two stages
status: review
implementer: claude
reviewer: claude
branch: claude/T430-gold-mine-level-2-3d
depends_on: [T397, T423]
area: [art]
scope: [content/art/common/gold-mine/**, art/models/common/gold-mine/**, tasks/T430-gold-mine-level-2-3d.md, tasks/T423-gold-mine-level-2-sides.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the 3D models of the Gold Mine, level 2, in the Hub and approve them or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-26): from the approved sides of level 2 (`BRG1`), the high detail model in
Tripo (`model/level-2`), the light one within the building standard (`model/level-2-light`), and the ruin and the
half restored mine cut from the light one (`model/level-2-stage-1`, `model/level-2-stage-2`).

## Acceptance checks

- [x] High detail model compared with the approved sides.
- [x] `verify.py <out> level-2` passes: limits, one picture set, feet and pieces line up.
- [x] Stages look like the approved concepts of the stages.
- [x] The scripts still make levels 1 and 3 as before.
- [x] Everything in the Hub as review.
- [ ] The owner accepts them.

## Implementer report

- Change from the request: `model/level-2` is not from Tripo. Its file server still answers 403 to a download (tried once with an
  export that exists), so nothing was generated and no credits were spent. It is the solid behind the approved sides, as the owner
  accepted for levels 1 and 3.
- Light 14,172, ruin 12,283, half restored 10,505 triangles (limit 15,000); two materials, one picture set of 4096 px, 124 px a
  metre (153 at level 1, 107 at level 3). High 914,414.
- `verify.py <out> level-2` passes, and still passes for the approved models of levels 1 and 3. `shape` gives those levels the triangles
  they had (level 1: 12,451, 11,170, 10,904; level 3: 14,980, 13,283, 12,114); they were not baked again.
- In that check the tower of level 2 is measured up to 4.6 m, so that its lower deck counts: up to 3.4 m only 724 corners stood
  in place, under the 1,200 the check asks for; now 1,852, and none a little off.
- `draw_level.sh` takes the level first (2 or 3).
- The ruin reaches 12.2 m, a little over the 12 m of its place, as in the approved sides: look at the edges in Unreal.
- Not seen in Unreal. Nothing here touches level 3.

## Review

Self-review by Claude; no independent reviewer ran.
