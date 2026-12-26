---
id: T449
title: Construction animation of the Dwarf Workshop, from empty ground to the finished building
status: review
implementer: claude
reviewer: claude
branch: claude/T449-workshop-going-up
depends_on: [T443]
area: [art]
scope: [content/art/dwarves/workshop/**, art/models/dwarves/workshop/**, tasks/T443-workshop-3d.md, tasks/T449-workshop-going-up.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Watch animation/construction (VA01) of the Dwarf Workshop in the Hub and approve or leave a note
---

## Goal

Owner request from the Hub Flow (2026-12-26): `animation/construction` for `dwarves/workshop`, from empty ground to the
finished building through its stages, in the game camera, driven by one progress number, so it can stop at any moment and
run backwards. Style Original (WBC2). Method of the Foundry (T442).

## Acceptance checks

- [x] `verify_going_up.py` passes: empty ground at 0; at 0.30, 0.56 and 1 the approved stages and light model; no jumps.
- [x] The film shows it in the game camera, with only Dwarven Smiths, each with a job.
- [x] A second film stops the work and runs it backwards.
- [ ] The owner approves; then mark `animation`.

## Implementer report

- 51 s and 15.5 s. `going_up.py` has the hours of every piece, `make_going_up.py` the shade, films and GLB.
- New here: a hoist behind the building, since the crane does not reach the chimneys. It is in no approved picture and is
  gone at stage 2, as is the order of the last third.
- 14,837 triangles at most at once (limit 15,000), 82,699 in the whole GLB.
- The clay in the tub is that of stage 1 throughout (up to 12 cm away from stage 2).
- Checked by eye, not measured: Smiths may pass through each other or poles for a moment.
- Rendered in Blender (Eevee) on the meadow of the approved pictures. Not in Unreal.

## Review

Self-review by Claude on frames of both films; no independent reviewer ran.
