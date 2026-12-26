---
id: T443
title: Dwarf Workshop in 3D, high detail, light and the two stages
status: review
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

- [x] High detail model compared with the approved sides.
- [x] `art/models/dwarves/workshop/verify.py` passes: limits, one picture set, walls of the stages line up.
- [x] Stages look like the approved concepts.
- [x] Everything in the Hub as review; `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts them; then mark `tripo` and `light`.

## Implementer report

- Not made in Tripo: an old export was tried again and its file server still answers 403. Nothing was generated, no
  credit spent. `model/body` is the Blender solid of the approved sides, baked, as for the Foundry and the Armory.
- Triangles: finished 8,345, stage 1 10,901, stage 2 14,191 (limit 15,000); high detail 571,185.
- `verify.py` passes. Walls of the stages on the finished ones: 99.9 % or more of the points that the finished
  building shows; what its porch covers is left out of the check.
- Outline against the approved pictures: 99.2 % or more the same; colour within 3 %, single materials within 7 %, but the
  planks of the door up to 14 % darker.
- Known, only up close: "Known" in `art/models/dwarves/workshop/README.md`, and the verdicts in the Hub.
- Not seen in Unreal.

## Review

Self-review by Claude, looking at the pictures; no independent reviewer ran.
