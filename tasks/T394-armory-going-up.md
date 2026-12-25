---
id: T394
title: Construction animation of the Dwarf Armory, from empty ground to the finished building
status: review
implementer: claude
reviewer: claude
branch: claude/T394-armory-going-up
depends_on: [T387]
area: [art]
scope: [content/art/dwarves/armory/**, art/models/dwarves/armory/**, tasks/T387-armory-3d.md, tasks/T394-armory-going-up.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Watch animation/construction (VA01) of the Dwarf Armory in the Hub and approve or leave a note
---

## Goal

Owner request from the Hub Flow (2026-12-25): `animation/construction` for `dwarves/armory`, from empty ground to the
finished building through its stages, in the game camera, driven by one progress number, so it can stop at any moment and
run backwards. Style Original (WBC2). Method of the Citadel (T350) and the Tower (T364).

## Acceptance checks

- [x] `verify_going_up.py` passes: empty ground at 0; at 0.30, 0.56 and 1 the approved stages and light model; no jumps.
- [x] The film shows it in the game camera, with only Dwarven Smiths, each with a job.
- [x] A second film stops the work and runs it backwards.
- [ ] The owner approves; then mark `animation`.

## Implementer report

- 43 s and 15.5 s. `going_up.py` has the hours of every piece, `make_going_up.py` the shade, films and GLB.
- `make_light.py ... places` packs the picture differently at every run; `align_places.py` corrects it, so the animation uses
  the picture set of the approved models. 547 faces that no approved model shows borrow a spot of their piece.
- Small differences from the approved stages: the clay in the tub is that of stage 1 throughout, and the inner face of the
  walls runs up to 20 cm from the approved corners, in the dark.
- After stage 2 the work needed things no approved picture shows: platforms, ladders and a higher mast. See the README.
- 25,768 triangles at most at once, over the 15,000 of a finished building, only while it is built (Tower: 22,468).
- Checked by eye, not measured: Smiths may pass through each other, poles or ladders for a moment.
- Rendered in Blender (Eevee) on the meadow of the approved pictures. Not in Unreal.

## Review

Self-review by Claude on frames of both films; no independent reviewer ran.
