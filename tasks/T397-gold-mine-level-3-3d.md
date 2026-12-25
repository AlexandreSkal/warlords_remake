---
id: T397
title: Gold Mine, level 3, in 3D: high detail, light and the two stages
status: in_progress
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

- [ ] High detail model compared with the approved sides.
- [ ] `verify.py <out> level-3` passes: limits, one picture set, feet and pieces line up.
- [ ] Stages look like the approved concepts of the stages.
- [ ] The scripts still make level 1 as before.
- [ ] Everything in the Hub as review.
- [ ] The owner accepts them.

## Implementer report

## Review

Self-review by Claude; no independent reviewer ran.
