---
id: T487
title: Dwarf College in 3D, high detail, light and the two stages
status: review
implementer: claude
reviewer: claude
branch: claude/T487-college-3d
depends_on: [T485]
area: [art]
scope: [content/art/dwarves/college/**, art/models/dwarves/college/**, tasks/T485-college-views.md, tasks/T487-college-3d.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve model/body, model/light, model/stage-1 and model/stage-2 in the Hub, or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-26): from the approved sides, the high detail model of the finished
College in Tripo (`model/body`), the light one within the building standard (`model/light`), and the foundation
and the half built one cut from the light one (`model/stage-1`, `model/stage-2`), so the walls line up, with
the scaffolding and the crane. Style Original (WBC2).

## Acceptance checks

- [x] High detail model compared with the approved sides.
- [x] `art/models/dwarves/college/verify.py` passes: limits, one picture set, walls of the stages line up.
- [x] Stages look like the approved concepts.
- [x] Everything in the Hub as review; `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts them; then mark `tripo` and `light`.

## Implementer report

- Not made in Tripo: an old export was tried again and its file server still answers 403. Nothing was generated, no
  credit spent. `model/body` is the Blender solid of the approved sides, baked, as for the other clay buildings.
- Triangles: finished 8,938, stage 1 4,725, stage 2 10,936 (limit 15,000); high detail 626,455.
- `verify.py` passes, 28 checks. The wall of the stages lies on the finished one, with the same place of the picture for
  99.6 % or more of the points.
- Outline against the approved pictures: finished 99.5 %, stages 98 % (a thin edge along poles and planks). Colour of the
  finished one within 7 %, the door up to 18 % darker; stages within 5 %.
- Still open from T482: a blue band at the waist. From behind, `team` shows only at the edge of the door arch.
- Not seen in Unreal.

## Review

Self-review by Claude, looking at the pictures; no independent reviewer ran.
