---
id: T448
title: Quarry, level 2, in 3D: high detail, light and the two stages
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T448-quarry-level-2-3d
depends_on: [T405, T438]
area: [art]
scope: [content/art/common/quarry/**, art/models/common/quarry/**, tasks/T448-quarry-level-2-3d.md, tasks/T438-quarry-level-2-sides.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Owner request from the Hub Flow (2026-12-26): from the approved sides of level 2 (`BRS1`), the high detail model in
Tripo (`model/level-2`), the light one within the building standard (`model/level-2-light`), and the ruin and the
half restored quarry cut from the light one (`model/level-2-stage-1`, `model/level-2-stage-2`).

## Acceptance checks

- [ ] High detail model compared with the approved sides.
- [ ] `verify.py <out> level-2` passes: limits, one picture set, unchanged rock in place, inside the 12 m of the place.
- [ ] Stages look like the approved concepts of the stages.
- [ ] The scripts still make levels 1 and 3 as before.
- [ ] Everything in the Hub as review.
- [ ] The owner accepts them.
