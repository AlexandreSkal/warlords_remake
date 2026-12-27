---
id: T504
title: Griffon in 3D, high detail and light models
status: review
implementer: claude
reviewer: claude
branch: claude/T504-griffon-3d
depends_on: [T499]
area: [art]
scope: [content/art/dwarves/aari/**, art/models/dwarves/aari/light/**, art/pipeline/README.md, tasks/T504-griffon-3d.md, tasks/T499-griffon-views.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve the high detail and light models of the Griffon in the Hub, or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-27): from the approved views, the high detail models in Tripo (art step 5),
then the light model inside the unit standard (art step 6).

## Acceptance checks

- [x] High detail body and wing, checked from all sides against the views.
- [x] Light set of the same shape, at most 6,000 triangles with both wings.
- [x] `verify.py` passes; the light set looks the same at game size.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts them; then mark `tripo` and `light`.

## Implementer report

- Change from the request: no model is from Tripo. Its file server still answers 403 to downloads here (one old export
  tried). Nothing was generated, no credit spent. Body and wing are modelled by script on the approved drawings.
- Light set 5,980 triangles: body with tail 3,820, wings 2 x 1,080. No open edges.
- Known up close: ankle bands soft at the corners, stretched colours on soles and inside of the legs. The beak is closed
  and one piece; the attack of WBC2 opens it, to decide in step 7.
- How to rebuild and notes for step 7: `art/models/dwarves/aari/light/README.md`. Not seen in Unreal.

## Review

Self-review by Claude, by eye beside the drawings and the high model and with `verify.py`; no independent reviewer ran.
