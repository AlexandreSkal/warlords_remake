---
id: T405
title: Quarry, level 3, in 3D: high detail, light and the two stages
status: in_progress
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
waiting_on:
owner_action:
---

## Goal

Owner request from the Hub Flow (2026-12-25): from the approved sides of level 3, the high detail model
(`model/level-3`), the light one within the building standard (`model/level-3-light`), and the ruin and the
half restored quarry cut from the light one (`model/level-3-stage-1`, `model/level-3-stage-2`).

## Acceptance checks

- [ ] High detail model compared with the approved sides.
- [ ] `verify.py <out> level-3` passes: limits, one picture set, unchanged rock in place, inside the 12 m of the place.
- [ ] Stages look like the approved concepts of the stages.
- [ ] The scripts still make level 1 as before.
- [ ] Everything in the Hub as review.
- [ ] The owner accepts them.
