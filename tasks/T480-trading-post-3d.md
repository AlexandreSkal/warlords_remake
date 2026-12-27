---
id: T480
title: Dwarf Trading Post in 3D, high detail, light and the two stages
status: review
implementer: claude
reviewer: claude
branch: claude/T480-trading-post-3d
depends_on: [T470]
area: [art]
scope: [content/art/dwarves/trading-post/**, art/models/dwarves/trading-post/**, tasks/T470-trading-post-views.md, tasks/T480-trading-post-3d.md, PROGRESS.md]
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
Trading Post in Tripo (`model/body`), the light one within the building standard (`model/light`), and the foundation
and the half built one cut from the light one (`model/stage-1`, `model/stage-2`), so the walls line up, with
the scaffolding and the crane. Style Original (WBC2).

## Acceptance checks

- [x] High detail model compared with the approved sides.
- [x] `art/models/dwarves/trading-post/verify.py` passes: limits, one picture set, walls of the stages line up.
- [x] Stages look like the approved concepts.
- [x] Everything in the Hub as review; `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts them; then mark `tripo` and `light`.

## Implementer report

- Not made in Tripo: an old export was tried again and its file server still answers 403. Nothing was generated, no
  credit spent. `model/body` is the Blender solid of the approved sides, baked, as for the other clay buildings.
- Triangles: finished 7,082, stage 1 6,331, stage 2 10,164 (limit 15,000); high detail 504,545.
- `verify.py` passes, 31 checks. Walls of the stages on the finished ones, with the same place of the picture: 99.3 % or more
  of the points.
- Outline against the approved pictures: finished 99.6 % or more the same, stages 99.1 % or more. Colour of the finished one
  within 9 %, of the stages within 4 %.
- Known, only up close: "Known" in `art/models/dwarves/trading-post/README.md`, and the verdicts in the Hub.
- Not seen in Unreal.

## Review

Self-review by Claude, looking at the pictures; no independent reviewer ran.
