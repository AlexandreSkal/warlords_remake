---
id: T505
title: Dragon in 3D, high detail and light models
status: review
implementer: claude
reviewer: claude
branch: claude/T505-dragon-3d
depends_on: [T500]
area: [art]
scope: [content/art/dwarves/aadr/**, art/models/dwarves/aadr/light/**, art/pipeline/README.md, tasks/T505-dragon-3d.md, tasks/T500-dragon-views.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve the high detail and light models of the Dragon in the Hub, or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-27): from the approved views, the high detail models in Tripo (art step 5),
then the light model inside the unit standard (art step 6).

## Acceptance checks

- [x] High detail body and wing, compared with the views.
- [x] Light set of the same shape, at most 6,000 triangles with both wings.
- [x] `verify.py` passes; the light set looks the same at game size.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts them; then mark `tripo` and `light`.

## Implementer report

- Change from the request: no model is from Tripo. Its file server still answers 403 (one old export tried), so nothing
  was generated and no credit spent. Body and wing were modelled in Blender on the approved drawings, as T404 did.
- High detail: body 721,692 triangles, wing 927,472. `drawings-and-model.png` in `model/body` compares them with the drawings.
- Light set 5,960 triangles: body 3,760, two wings of 1,100. Closed, no edge with more than two faces, the body the same
  on both sides.
- Changed from the drawing from above: the rear of each wing stands up to 0.18 m further out, because its last finger
  went through the thigh.
- Known: from straight ahead the eyes are darker than drawn; horns and claws slightly angular up close. Not seen in Unreal.
- Sizes, places and notes for step 7 in `art/models/dwarves/aadr/light/README.md`.

## Review

Self-review by Claude, by eye against the drawings and with `verify.py`; no independent reviewer ran.
