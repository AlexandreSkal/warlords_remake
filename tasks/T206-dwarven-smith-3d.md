---
id: T206
title: Dwarven Smith in 3D, high detail and light models
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T206-dwarven-smith-3d
depends_on: [T193]
area: [art]
scope: [content/art/dwarves/dwarven-smith/**, art/models/dwarves/dwarven-smith/light/**, tasks/T206-dwarven-smith-3d.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Owner request from the Hub Flow (2026-12-24): from the approved views, the
high detail models in Tripo (art step 5), then the light model inside the
unit standard (art step 6).

## Acceptance checks

- [ ] High detail body, cap, hammer and tongs, checked from four sides.
- [ ] Light set of the same shape with two hammers, at most 6,000 triangles together.
- [ ] `verify.py` passes; the light set looks the same at game size.
- [ ] Everything in the Hub as review.
