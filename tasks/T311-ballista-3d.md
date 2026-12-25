---
id: T311
title: Dwarf Ballista in 3D, high detail and light models
status: review
implementer: claude
reviewer: claude
branch: claude/T311-ballista-3d
depends_on: [T305]
area: [art]
scope: [content/art/dwarves/ballista/**, art/models/dwarves/ballista/light/**, art/pipeline/README.md, tasks/T305-ballista-views.md, tasks/T311-ballista-3d.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/light and model/body (VA01) in the Hub; accept the Blender solid in place of Tripo and start the rig, or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-24): from the approved views, the high
detail models in Tripo (art step 5), then the light model inside the unit
standard (art step 6).

## Acceptance checks

- [x] High detail model of the six parts, compared with the views.
- [x] Light set of the same shape, at most 6,000 triangles together.
- [x] `verify.py` passes; the light set looks the same at game size.
- [x] Everything in the Hub as review.
- [ ] Owner accepts them; then mark `tripo` and `light`.

## Implementer report

- Change from the request: the high detail models are not from Tripo. Tripo ran once, on
  the carriage (about 45 credits by the reference table): it closed the open floor and
  added two posts. The solid behind the approved views is exact, so all six parts use it.
  Both are side by side in `model/body`, `tripo-above-solid-below.png`.
- Light set 5,903 triangles with four wheels, planned faces with the sizes of the solid.
- The front and rear wheels of a side now have the same rust; in the views they differed.
- Known up close: the string is a plain bar with the twist painted on, wheels and bow are
  slightly angular.
- Sizes, axes and notes for step 7 in `art/models/dwarves/ballista/light/README.md`.

## Review

Self-review by Claude; no independent reviewer ran.
