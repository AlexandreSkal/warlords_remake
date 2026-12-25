---
id: T345
title: Eagle in 3D, high detail and light models
status: review
implementer: claude
reviewer: claude
branch: claude/T345-eagle-3d
depends_on: [T338]
area: [art]
scope: [content/art/dwarves/aaeg/**, art/models/dwarves/aaeg/light/**, tasks/T345-eagle-3d.md, tasks/T338-eagle-views.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Accept the 3D of the Eagle in the Hub, or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-25): from the accepted views, the
high detail models in Tripo (art step 5), then the light model inside the
unit standard (art step 6).

## Acceptance checks

- [x] High detail body and wing, checked from four sides.
- [x] Light set of the same shape, at most 6,000 triangles together.
- [x] `verify.py` passes; the light set looks the same at game size.
- [x] Everything in the Hub as review.
- [ ] Owner accepts the high detail and light models.

## Implementer report

- Tripo: two multiview runs, one take each (about 90 credits by the table of T302). Body
  987k triangles, wing 954k. The wings are thin in the four sides, so body and
  wing got their own pictures from the solid of T338 (`piece_views.py`).
- Light set: body 3,400, wings 2 x 1,176, tail 224 = 5,976 triangles. `verify.py` passes.
- The tail is built from the approved top view, without a high model.
- Compared at game size piece by piece, and the set with VA02 by eye.
- Known: the face is plainer than in VA02, as in the accepted side views; one wing
  edge has more than two faces. Join, one texture and skeleton belong to step 7:
  `art/models/dwarves/aaeg/light/README.md`.

## Review

Self-review by Claude on enlarged pictures; no independent reviewer ran.
