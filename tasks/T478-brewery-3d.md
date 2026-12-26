---
id: T478
title: Dwarf Brewery in 3D, high detail, light and the two stages
status: review
implementer: claude
reviewer: claude
branch: claude/T478-brewery-3d
depends_on: [T472]
area: [art]
scope: [content/art/dwarves/brewery/**, art/models/dwarves/brewery/**, tasks/T472-brewery-views.md, tasks/T478-brewery-3d.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the four models in the Hub; going on to the construction animation accepts them
---

## Goal

Owner request from the Hub Flow (2026-12-26): from the approved sides, the high detail model of the finished
Brewery in Tripo (`model/body`), the light one within the building standard (`model/light`), and the foundation
and the half built Brewery cut from the light one (`model/stage-1`, `model/stage-2`), so the walls line up, with
the scaffolding and the crane. Style Original (WBC2).

## Acceptance checks

- [x] High detail model compared with the approved sides.
- [x] `art/models/dwarves/brewery/verify.py` passes: limits, one picture set, walls of the stages line up.
- [x] Stages look like the approved concepts.
- [x] Everything in the Hub as review; `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts them; then mark `tripo` and `light`.

## Implementer report

- Not made in Tripo: an old export was tried again and its file server still answers 403. Nothing was generated, no
  credit spent. `model/body` is the Blender solid of the approved sides, baked, as for the Foundry and the Workshop.
- Triangles: finished 10,273, stage 1 7,022, stage 2 11,485 (limit 15,000); high detail 555,862.
- `verify.py` passes. The reveals of the openings are left out of its check of the walls: the finished building has none.
- Light models against the approved pictures: outline 99.2 % or more the same, colour of the whole within 5 %;
  single materials within 8 %, but the arch up to 10 % darker. High detail: outline 99.9 %, 5 % lighter, clay up to 10 %.
- Known, only up close: "Known" in `art/models/dwarves/brewery/README.md`, and the verdicts in the Hub.
- Not seen in Unreal.

## Review

Self-review by Claude, looking at the pictures; no independent reviewer ran.
