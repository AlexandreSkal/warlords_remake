---
id: T434
title: Dwarf Foundry in 3D, high detail, light and the two stages
status: review
implementer: claude
reviewer: claude
branch: claude/T434-foundry-3d
depends_on: [T421]
area: [art]
scope: [content/art/dwarves/foundry/**, art/models/dwarves/foundry/**, tasks/T421-foundry-views.md, tasks/T434-foundry-3d.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: accept or comment on the 3D models of the Foundry in the Hub
---

## Goal

Owner request from the Hub Flow (2026-12-26): from the approved sides, the high detail model of the finished
Foundry in Tripo (`model/body`), the light one within the building standard (`model/light`), and the foundation
and the half built Foundry cut from the light one (`model/stage-1`, `model/stage-2`), so the walls line up, with
the scaffolding and the crane. Style Original (WBC2).

## Acceptance checks

- [x] High detail model compared with the approved sides.
- [x] `art/models/dwarves/foundry/verify.py` passes: limits, one picture set, walls of the stages line up.
- [x] Stages look like the approved concepts.
- [x] Everything in the Hub as review; `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts them; then mark `tripo` and `light`.

## Implementer report

- Not made in Tripo: an old export was tried again and its file server still answers 403. Nothing was generated, no
  credit spent. `model/body` is the Blender solid of the approved sides, baked, as for the Armory and the clay Citadel.
- Triangles: finished 8,450, stage 1 8,211, stage 2 12,658 (limit 15,000); high detail 733,558.
- `verify.py` passes. Walls of the stages on the finished ones: 99.6 % and 99.9 % of the points.
- Outline against the approved pictures: 98.4 % or more the same; colour within 6 %.
- Known, only up close: "Known" in `art/models/dwarves/foundry/README.md`, and the verdicts in the Hub.
- Not seen in Unreal. The Smiths of the `in-game` pictures have the size from before T420, as in the approved ones.

## Review

Self-review by Claude, looking at the pictures; no independent reviewer ran.
