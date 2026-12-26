---
id: T479
title: Dwarf Mortar in 3D, high detail, light and the two stages
status: review
implementer: claude
reviewer: claude
branch: claude/T479-mortar-3d
depends_on: [T471]
area: [art]
scope: [content/art/dwarves/mortar/**, art/models/dwarves/mortar/**, tasks/T471-mortar-views.md, tasks/T479-mortar-3d.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the four models in the Hub; go on to the construction animation there, or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-26): from the approved sides, the high detail model of the finished
Mortar in Tripo (`model/body`), the light one within the building standard (`model/light`), and the foundation
and the half built machine cut from the light one (`model/stage-1`, `model/stage-2`), so the walls line up, with
the scaffolding and the crane. Style Original (WBC2).

## Acceptance checks

- [x] High detail model compared with the approved sides.
- [x] `art/models/dwarves/mortar/verify.py` passes: limits, one picture set, parts of the stages line up.
- [x] Stages look like the approved concepts.
- [x] Everything in the Hub as review; `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts them; then mark `tripo` and `light`.

## Implementer report

- Not made in Tripo: an old export was tried again and its file server still answers 403. Nothing was generated, no
  credit spent. `model/body` is the Blender solid of the approved sides, baked, as for the Workshop and the Foundry.
- Triangles: finished 7,369, stage 1 7,612, stage 2 12,298 (limit 15,000); high detail 598,125.
- `verify.py` passes. Parts of the stages on the finished ones: 99 % or more of the points that the finished machine shows.
- Against the approved pictures: outline 99.5 % the same (stages 98.7 %); colour within 3 % (stages 5 %), the bowl in the
  shade up to 15 % darker.
- New here: a fourth picture for what glows (grate, brazier). The import into Unreal has to connect it.
- Known, only up close: the ribs of the hoses are only on their picture; under the grate the coals look flat.
- Not seen in Unreal.

## Review

Self-review by Claude, looking at the pictures of every model; no independent reviewer ran.
