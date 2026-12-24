---
id: T206
title: Dwarven Smith in 3D, high detail and light models
status: review
implementer: claude
reviewer: claude
branch: claude/T206-dwarven-smith-3d
depends_on: [T193]
area: [art]
scope: [content/art/dwarves/dwarven-smith/**, art/models/dwarves/dwarven-smith/light/**, tasks/T206-dwarven-smith-3d.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the light model of the Dwarven Smith in the Hub (model/light) and go on to the rig, or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-24): from the approved views, the
high detail models in Tripo (art step 5), then the light model inside the
unit standard (art step 6).

## Acceptance checks

- [x] High detail body, cap, hammer and tongs, checked from four sides.
- [x] Light set of the same shape with two hammers, at most 6,000 triangles together.
- [x] `verify.py` passes; the light set looks the same at game size.
- [x] Everything in the Hub as review.
- [ ] Owner accepts them; then mark `tripo` and `light`.

## Implementer report

- Four Tripo multiview runs, one take each, and one Smart Low Poly run for the
  body: about 175 credits by the reference table (45 + 3 x 30 + 40).
- High detail: body 996k triangles, cap 487k, hammer 499k, tongs 498k.
- Hammer and tongs were sent with front and left only, used again for back and
  right: those two views are mirrored copies.
- Light set: 5,834 triangles with both hammers; `verify.py` passes.
- Fixed on the light body: holes in the shirt, at the strap crossing and under
  the beard, and the blue of the shirt. It is a little greyer than the
  Runner's, as in the approved concept.
- Joining, one texture, rig and the final fit of the gear belong to step 7.

## Review

Self-review by Claude; no independent reviewer ran.
