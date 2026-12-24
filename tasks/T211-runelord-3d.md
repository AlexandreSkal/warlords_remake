---
id: T211
title: RuneLord in 3D, high detail and light models
status: review
implementer: claude
reviewer: claude
branch: claude/T211-runelord-3d
depends_on: [T208]
area: [art]
scope: [content/art/dwarves/runelord/**, art/models/dwarves/runelord/light/**, art/pipeline/README.md, tasks/T208-runelord-views.md, tasks/T211-runelord-3d.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/light, model/body and model/staff of the RuneLord (VA01) in the Hub; start the next stage or ask for a new version
---

## Goal

Owner request from the Hub Flow (2026-12-24): from the approved views, the
high detail models in Tripo (art step 5), then the light model inside the
unit standard (art step 6).

## Acceptance checks

- [x] High detail body and staff, checked from four sides.
- [x] Light set of the same shape, at most 6,000 triangles together.
- [x] `verify.py` passes; the light set looks the same at game size.
- [x] Everything in the Hub as review.
- [ ] Owner accepts them; then mark `tripo` and `light`.

## Implementer report

- Tripo: two multiview runs, one take each, about 75 credits by the reference
  table (45 + 30). No Smart Low Poly run: the body is reduced from the high model.
- High detail: body 983k triangles, staff 494k.
- Light set: body 5,550 and staff 324 = 5,874 triangles; `verify.py` passes; the
  body has no open edges.
- Corrected against the views: sash, mail, irises, a black spot on a thumb.
- Known: up close the finger tips, ears and hair outline are angular, and thin
  pale slivers show under the mail hem. Neither shows at game size.
- The staff only stands beside him; grip, join, one texture and rig belong to step 7.

## Review

Self-review by Claude; no independent reviewer ran.
