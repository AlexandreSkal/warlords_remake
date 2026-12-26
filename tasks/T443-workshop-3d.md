---
id: T443
title: Dwarf Workshop in 3D, high detail, light and the two stages
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T443-workshop-3d
depends_on: [T429]
area: [art]
scope: [content/art/dwarves/workshop/**, art/models/dwarves/workshop/**, tasks/T429-workshop-views.md, tasks/T443-workshop-3d.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: accept or comment on the 3D models of the Workshop in the Hub
---

## Goal

Owner request from the Hub Flow (2026-12-26): from the approved sides, the high detail model of the finished
Workshop in Tripo (`model/body`), the light one within the building standard (`model/light`), and the foundation
and the half built Workshop cut from the light one (`model/stage-1`, `model/stage-2`), so the walls line up, with
the scaffolding and the crane. Style Original (WBC2).

## Acceptance checks

- [ ] High detail model compared with the approved sides.
- [ ] `art/models/dwarves/workshop/verify.py` passes: limits, one picture set, walls of the stages line up.
- [ ] Stages look like the approved concepts.
- [ ] Everything in the Hub as review; `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts them; then mark `tripo` and `light`.
