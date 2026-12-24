---
id: T297
title: Human Peasant in 3D, high detail and light models
status: review
implementer: claude
reviewer: claude
branch: claude/T297-peasant-3d
depends_on: [T295]
area: [art]
scope: [content/art/humans/peasant/**, art/models/humans/peasant/light/**, tasks/T295-peasant-views.md, tasks/T297-peasant-3d.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/body, model/hammer and model/light (VA01) in the Hub; start the rig or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-24): from the approved views, the
high detail models in Tripo (art step 5), then the light model inside the
unit standard (art step 6).

## Acceptance checks

- [x] High detail body and pick hammer, checked from four sides.
- [x] Light set of the same shape, at most 6,000 triangles together.
- [x] `verify.py` passes; the light set looks the same at game size.
- [x] Everything in the Hub as review.
- [ ] Owner accepts them; then mark `tripo` and `light`.

## Implementer report

- Tripo: two multiview runs, one take each, about 75 credits by the reference
  table (45 + 30). The body is reduced from the high model by script.
- High detail: body 993k triangles, hammer 485k.
- Light set: body 5,700 (no open edges), hammer 296 = 5,996 triangles;
  `verify.py` passes.
- Faces folded onto each other in the texture painted a blue notch on the jerkin;
  the script now finds them and gives them their own place.
- Known: up close fingertips and hair ends are angular; not visible at game size.
- Grip, join, one texture and rig belong to step 7; sizes and weights in
  `art/models/humans/peasant/light/README.md`.

## Review

Self-review by Claude; no independent reviewer ran.
