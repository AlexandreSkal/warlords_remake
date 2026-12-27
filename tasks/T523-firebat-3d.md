---
id: T523
title: Firebat in 3D, high detail and light models
status: review
implementer: claude
reviewer: claude
branch: claude/T523-firebat-3d
depends_on: [T521]
area: [art]
scope: [content/art/dwarves/aafb/**, art/models/dwarves/aafb/light/**, tasks/T523-firebat-3d.md, tasks/T521-firebat-views.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Accept the 3D models of the Firebat in the Hub, or ask for changes.
---

## Goal

Owner request from the Hub Flow (2026-12-27): from the approved views, the high detail models in Tripo (art step 5),
then the light model inside the unit standard (art step 6).

## Acceptance checks

- [x] High detail body and wing from Tripo, compared with the views.
- [x] Light set of the same shape, at most 6,000 triangles with both wings.
- [x] `verify.py` passes; the light set looks the same at game size.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts them; then mark `tripo` and `light`.

## Implementer report

- Two Tripo runs (HD v3.5, multiview), one take each, about 90 credits by the reference table.
- Light set 4,996 triangles: body 2,996, two wings of 1,000. Closed, no edge with more than two faces, the body the same on both sides.
- Colours Tripo shifted are back to those of the views in the light model only; the high models keep them.
- Not seen in Unreal. Sizes, places and notes for step 7 in `art/models/dwarves/aafb/light/README.md`.
- Still open from T516: in WBC2 and in our balance it belongs to the Dark Dwarves and the Daemons.

## Review

Self-review by Claude, by eye beside the views and the high models and with `verify.py`; no independent reviewer ran.
