---
id: T302
title: Daemon in 3D, high detail and light models
status: review
implementer: claude
reviewer: claude
branch: claude/T302-daemon-3d
depends_on: [T298]
area: [art]
scope: [content/art/daemons/aade/**, art/models/daemons/daemon/light/**, tasks/T298-daemon-views.md, tasks/T302-daemon-3d.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/body, model/wing and model/light (VA01) in the Hub; start the rig or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-24): from the approved views, the
high detail models in Tripo (art step 5), then the light model inside the
unit standard (art step 6).

## Acceptance checks

- [x] High detail body and wing, checked from four sides.
- [x] Light set of the same shape, at most 6,000 triangles together.
- [x] `verify.py` passes; the light set looks the same at game size.
- [x] Everything in the Hub as review.
- [ ] Owner accepts them; then mark `tripo` and `light`.

## Implementer report

- Tripo: three multiview runs, one take each, about 120 credits by the reference
  table (45 + 45 + 30).
- High detail: body 997k triangles, wing 991k. The whip (497k) came out twice too
  thick with holes in the braid; it is kept as `soft_fail` and not used.
- Light set: body 4,200, wings 2 x 780, whip 236 = 5,996 triangles. The whip is
  built in Blender from the approved picture.
- Known: up close the head, fingertips and wing edge are angular; not visible at
  game size. The whip's sides show the braid mirrored.
- Grip, join, one texture, wing and whip bones belong to step 7: see
  `art/models/daemons/daemon/light/README.md`.

## Review

Self-review by Claude; no independent reviewer ran.
