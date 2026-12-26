---
id: T430
title: Gold Mine, level 2, in 3D: high detail, light and the two stages
status: in-progress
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
waiting_on:
owner_action:
---

## Goal

Owner request from the Hub Flow (2026-12-26): from the approved sides of level 2 (`BRG1`), the high detail model in
Tripo (`model/level-2`), the light one within the building standard (`model/level-2-light`), and the ruin and the
half restored mine cut from the light one (`model/level-2-stage-1`, `model/level-2-stage-2`).

## Acceptance checks

- [ ] High detail model compared with the approved sides.
- [ ] `verify.py <out> level-2` passes: limits, one picture set, feet and pieces line up.
- [ ] Stages look like the approved concepts of the stages.
- [ ] The scripts still make levels 1 and 3 as before.
- [ ] Everything in the Hub as review.
- [ ] The owner accepts them.
