---
id: T451
title: Dwarf Eyrie in 3D, levels 1 to 3, high detail, light and the two stages
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T451-eyrie-3d
depends_on: [T439]
area: [art]
scope: [content/art/dwarves/eyrie/**, art/models/dwarves/eyrie/**, tasks/T439-eyrie-views.md, tasks/T451-eyrie-3d.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Owner request from the Hub Flow (2026-12-26): from the approved sides, the high detail model of the finished Eyrie in
Tripo (`model/body`), the light one within the building standard (`model/light`), and the foundation and the half built
Eyrie from the light one (`model/stage-1`, `model/stage-2`), with the scaffolding and the crane. In the same run levels 2
and 3 (`model/level-n`, `model/level-n-light`), each on the light model of the level below, so nothing jumps.
Style Original (WBC2).

## Acceptance checks

- [ ] High detail models compared with the approved sides.
- [ ] `art/models/dwarves/eyrie/verify.py` passes for the three levels: limits, one picture set a level, shared rock, stones and nest line up.
- [ ] Stages look like the approved concepts.
- [ ] Everything in the Hub as review; `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts them; then mark `tripo` and `light`.

## Implementer report

## Review
