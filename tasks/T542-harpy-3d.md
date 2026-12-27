---
id: T542
title: Harpy in 3D, high detail and light models
status: review
implementer: claude
reviewer: claude
branch: claude/T542-harpy-3d
depends_on: [T526]
area: [art]
scope: [content/art/dwarves/aaha/**, art/models/dwarves/aaha/light/**, art/pipeline/styles/dwarves.md, tasks/T542-harpy-3d.md, tasks/T526-harpy-views.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve the high detail body and wing and the light model of the Harpy in the Hub, or ask for a new version.
---

## Goal

Owner request from the Hub Flow (2026-12-27): from the approved views, the high detail models in Tripo (art step 5),
then the light model inside the unit standard (art step 6).

## Acceptance checks

- [x] High detail body and wing from Tripo, compared with the views.
- [x] Light set of the same shape, at most 6,000 triangles with both wings.
- [x] `verify.py` passes; the light set looks the same at game size.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepted them; then the Hub marks `tripo` and `light`.

## Implementer report

- Two Tripo runs (HD v3.5, multiview), one take each. The credits charged were not read; the Firebat noted about 90 for the same two.
- Light set 5,972 triangles: body 4,098, two wings of 937. Closed; the body is the same on both sides.
- Corrected in the light model: height of the wing (Tripo made it 10% taller), blue, skin, orange and brown back to the views,
  grey spots between the feather tips.
- Known: the wing is flatter in depth than drawn; hair, shoulders and heels slightly angular up close.
- Not seen in Unreal. Notes for step 7 in `art/models/dwarves/aaha/light/README.md`.
- Still open from T519: in WBC2 and in our balance she does not belong to the Dwarves.

## Review

Self-review by Claude, by eye beside the views and the high models and with `verify.py`; no independent reviewer ran.
