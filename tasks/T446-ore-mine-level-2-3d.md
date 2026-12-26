---
id: T446
title: Ore Mine, level 2, in 3D: high detail, light and the two stages
status: review
implementer: claude
reviewer: claude
branch: claude/T446-ore-mine-level-2-3d
depends_on: [T395, T437]
area: [art]
scope: [content/art/common/ore-mine/**, art/models/common/ore-mine/**, tasks/T446-ore-mine-level-2-3d.md, tasks/T437-ore-mine-level-2-sides.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the detailed and light models, the ruin and the half restored stage of the Ore Mine, level 2, in the Hub and approve them or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-26): from the approved sides of level 2 (`BRM1`), the high detail model in
Tripo (`model/level-2`), the light one within the building standard (`model/level-2-light`), and the ruin and the
half restored mine cut from the light one (`model/level-2-stage-1`, `model/level-2-stage-2`).

## Acceptance checks

- [x] High detail model compared with the approved sides.
- [x] `verify.py <out> level-2` passes: limits, one picture set, walls line up, inside the 12 m of the place.
- [x] Stages look like the approved concepts of the stages.
- [x] The scripts still make levels 1 and 3 as before.
- [x] Everything in the Hub as review.
- [ ] The owner accepted them.

## Implementer report

- Change from the request: `model/level-2` is not from Tripo. Its file server still answers 403 to a download (tried once with an
  export that exists), so nothing was generated and no credits were spent. It is the solid behind the approved sides, as the owner
  accepted for levels 1 and 3.
- Light 12,217, ruin 14,884, half restored 9,999 triangles (limit 15,000); two materials, one picture set of 4096 px, 146 px a
  metre. High 381,054.
- `verify.py <out> level-2` passes, and still passes for the approved models of levels 1 and 3. `shape` gives those levels the
  triangles they had, give or take 2 (level 1: 9,240, 13,427, 9,250; level 3: 14,194, 14,909, 11,118; fallen pieces land up to
  8 mm elsewhere in each run); they were not baked again.
- The ruin leaves out its 202 smallest crumbs to stay in the limit.
- `draw_level.sh` takes the level first (2 or 3).
- No flames in the models: only the battle picture of the light model shows them.
- Not seen in Unreal. Nothing here touches level 3.

## Review

Self-review by Claude; no independent reviewer ran.
