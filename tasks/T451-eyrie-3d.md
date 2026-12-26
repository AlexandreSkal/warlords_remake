---
id: T451
title: Dwarf Eyrie in 3D, levels 1 to 3, high detail, light and the two stages
status: review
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
waiting_on: owner
owner_action: accept or comment on the 3D models of the Eyrie (levels 1 to 3) in the Hub
---

## Goal

Owner request from the Hub Flow (2026-12-26): from the approved sides, the high detail model of the finished Eyrie in
Tripo (`model/body`), the light one within the building standard (`model/light`), and the foundation and the half built
Eyrie from the light one (`model/stage-1`, `model/stage-2`), with the scaffolding and the crane. In the same run levels 2
and 3 (`model/level-n`, `model/level-n-light`), each on the light model of the level below, so nothing jumps.
Style Original (WBC2).

## Acceptance checks

- [x] High detail models compared with the approved sides.
- [x] `art/models/dwarves/eyrie/verify.py` passes for the three levels: limits, one picture set a level, shared rock, stones and nest line up.
- [x] Stages look like the approved concepts.
- [x] Everything in the Hub as review; `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts them; then mark `tripo` and `light`.

## Implementer report

- Not from Tripo: its file server still answers 403 to downloads here (an old export tried again, nothing generated, no
  credit spent). The high detail models are the approved Blender solids, baked, as for the Foundry and the Workshop.
- Triangles, limit 15,000: level 1 11,317; stage 1 12,135; stage 2 14,053; level 2 9,980; level 3 13,215. `verify.py` passes for all.
- Against the approved sides (`compose.py`): outline of the light models 98 to 99 % the same, of the high ones 99.7 % or more.
- Found on the last look and fixed before the Hub: the pad of straw of stage 2 had an open top (its faces were turned
  inwards), and a few thin roots wore the colour of rock or egg. `verify.py` now looks for holes from above and from the game camera.
- Known: up close the nest has a smooth outline and flat faces; the straw of the high models is 10 % darker than approved;
  the hood of level 3 passes the plot by 1.3 m at the back, from about 3 m up, to settle in the game step.
- Not seen in Unreal. No level above has to be redone: all were made in this run.

## Review

Self-review by Claude, looking at the pictures of every model; no independent reviewer ran.
