---
id: T304
title: Minotaur in 3D, high detail and light models
status: review
implementer: claude
reviewer: claude
branch: claude/T304-minotaur-3d
depends_on: [T296]
area: [art]
scope: [content/art/minotaurs/minotaur/**, art/models/minotaurs/minotaur/light/**, tasks/T296-minotaur-views.md, tasks/T304-minotaur-3d.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/body, model/flail and model/light (VA01) in the Hub; start the rig or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-24): from the approved views, the
high detail models in Tripo (art step 5), then the light model inside the
unit standard (art step 6).

## Acceptance checks

- [x] High detail body and flail, checked from four sides.
- [x] Light set of the same shape, at most 6,000 triangles together.
- [x] `verify.py` passes; the light body looks the same at game size.
- [x] Everything in the Hub as review.
- [ ] Owner accepts them; then mark `tripo` and `light`.

## Implementer report

- Body: one Tripo multiview run, one take, about 45 credits by the reference
  table; 998k triangles.
- Flail: not made in Tripo, a change from the request. The views are renders of
  a Blender solid, so that solid is the high detail model (60k triangles).
- Light set: body 5,110 (no open edges), flail 884 = 5,994 triangles;
  `verify.py` passes. One very small folded face was left in the body texture.
- Breeches pulled to the colour of the views; Tripo made them more orange.
- Known: the eyes are narrower than in the views; up close horn tips, fingertips
  and chain are angular and the studs end in a point instead of a blunt tip.
- Grip, chain, join, one texture and rig belong to step 7; sizes in
  `art/models/minotaurs/minotaur/light/README.md`.

## Review

Self-review by Claude; no independent reviewer ran.
