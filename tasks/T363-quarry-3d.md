---
id: T363
title: Quarry in 3D, high detail, light and the two stages
status: in_progress
implementer: claude
reviewer: claude
branch: claude/T363-quarry-3d
depends_on: [T358]
area: [art]
scope: [content/art/common/quarry/**, art/models/common/quarry/**, art/models/common/light_set.py, tasks/T358-quarry-views.md, tasks/T363-quarry-3d.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: none
owner_action: none
---

## Goal

Owner request from the Hub Flow (2026-12-25): from the approved sides, the high detail model of the
finished quarry in Tripo (`model/body`), the light one within the building standard (`model/light`), and
the ruin and the half restored quarry cut from the light one (`model/stage-1`, `model/stage-2`), without
builders, scaffolding or crane, with one clear spot for the colour of the owner.

## Acceptance checks

- [ ] High detail model compared with the approved sides.
- [ ] `art/models/common/quarry/verify.py` passes: limits, one picture set, pieces line up.
- [ ] Stages look like the approved concepts of the stages.
- [ ] Everything in the Hub as review.
- [ ] Owner accepts them; then mark `tripo` and `light`.
