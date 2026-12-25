---
id: T395
title: Ore Mine, level 3, in 3D: high detail, light and the two stages
status: in-progress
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
waiting_on:
owner_action:
---

## Goal

Owner request from the Hub Flow (2026-12-25): from the approved sides of level 3, the high detail model
(`model/level-3`), the light one within the building standard (`model/level-3-light`), and the ruin and the
half restored mine cut from the light one (`model/level-3-stage-1`, `model/level-3-stage-2`).

## Acceptance checks

- [ ] High detail model compared with the approved sides.
- [ ] `verify.py <out> level-3` passes: limits, one picture set, walls line up, inside the 12 m of the place.
- [ ] Stages look like the approved concepts of the stages.
- [ ] The scripts still make level 1 as before.
- [ ] Everything in the Hub as review.
- [ ] The owner accepts them.
