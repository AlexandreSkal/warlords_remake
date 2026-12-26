---
id: T442
title: Construction animation of the Dwarf Foundry, from empty ground to the finished building
status: review
implementer: claude
reviewer: claude
branch: claude/T442-foundry-going-up
depends_on: [T434]
area: [art]
scope: [content/art/dwarves/foundry/**, art/models/dwarves/foundry/**, tasks/T434-foundry-3d.md, tasks/T442-foundry-going-up.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Watch animation/construction (VA01) of the Dwarf Foundry in the Hub and approve or leave a note
---

## Goal

Owner request from the Hub Flow (2026-12-26): `animation/construction` for `dwarves/foundry`, from empty ground to the
finished building through its stages, in the game camera, driven by one progress number, so it can stop at any moment and
run backwards. Style Original (WBC2). Method of the clay Citadel, the Tower (T364) and the Armory (T394).

## Acceptance checks

- [x] `verify_going_up.py` passes: empty ground at 0; at 0.30, 0.56 and 1 the approved stages and light model; no jumps.
- [x] The film shows it in the game camera, with only Dwarven Smiths, each with a job.
- [x] A second film stops the work and runs it backwards.
- [ ] The owner approves; then mark `animation`.

## Implementer report

- 51 s and 15.5 s. `going_up.py` has the hours of every piece, `make_going_up.py` the shade, films and GLB.
- New here: the crag grows spot by spot round boulders that Smiths roll up from the pile; axle and hub, then the hoop,
  go up a slipway; the saw blade is stood up and rolled round the back into its frame.
- `make_light.py ... places` packs the picture differently at every run; `align_places.py` corrects it, so the animation
  uses the picture set of the approved models. 10 faces that no approved model shows borrow a spot of the crag.
- Small differences from the approved stages: corners up to 3.4 cm away, and the clay in the tub is that of stage 1
  throughout (up to 12 cm).
- The slipway and the order of the last third are in no approved picture.
- 14,817 triangles at most at once (limit 15,000), 88,888 in the whole GLB.
- Checked by eye, not measured: Smiths may pass through each other, poles or ladders for a moment;
  when the work is taken down, two cross the saw that lies on the ground.
- Rendered in Blender (Eevee) on the meadow of the approved pictures. Not in Unreal.

## Review

Self-review by Claude on frames of both films; no independent reviewer ran.
