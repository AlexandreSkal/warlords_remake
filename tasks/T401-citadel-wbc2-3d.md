---
id: T401
title: Citadel, Original (WBC2) style, in 3D at its five levels, with the two building stages
status: in_progress
implementer: claude
reviewer: claude
branch: claude/T401-citadel-wbc2-3d
depends_on: [T392]
area: [art]
scope: [content/art/dwarves/citadel-wbc2/**, art/models/dwarves/citadel-wbc2/**, tasks/T392-citadel-wbc2-sides.md, tasks/T401-citadel-wbc2-3d.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: none
---

## Goal

Owner request from the Hub Flow (2026-12-25): from the approved sides, the high detail model of the finished
clay Citadel in Tripo (`model/body`), the light one within the building standard (`model/light`), and the
foundation and half built stage cut from it (`model/stage-1`, `model/stage-2`), with scaffolding and crane.
Then levels 2 to 5: `model/level-n` and `model/level-n-light`, each on the light model of the level below, so
nothing jumps when the level changes. Commit level by level, from the lowest up.

## Acceptance checks

- [ ] High detail models compared with the approved sides.
- [ ] `art/models/dwarves/citadel-wbc2/verify.py` passes: limits, walls of stages and levels line up.
- [ ] Everything in the Hub as review; `node hub/server/art-cli.js validate` reports no problems.
- [ ] The owner accepts them; then mark `tripo` and `light`.
