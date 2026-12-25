---
id: T364
title: Construction animation of the Dwarf Tower, from empty ground to the finished tower
status: review
implementer: claude
reviewer: claude
branch: claude/T364-tower-dwarf-going-up
depends_on: [T361]
area: [art]
scope: [content/art/dwarves/tower-dwarf/**, art/models/dwarves/tower-dwarf/**, tasks/T361-tower-dwarf-3d.md, tasks/T364-tower-dwarf-going-up.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Watch animation/construction (VA01) of the Dwarf Tower in the Hub and approve or leave a note
---

## Goal

Owner request from the Hub Flow (2026-12-25): `animation/construction` for `dwarves/tower-dwarf`, from empty ground to
the finished tower through its stages, in the game camera, driven by one progress number, so it can stop at any moment
and run backwards. Method of the Citadel (T350).

## Acceptance checks

- [x] `verify_going_up.py` passes: empty ground at 0; at 0.30, 0.56 and 1 the approved stages and light model; no jumps.
- [x] The film shows it in the game camera, with only Dwarven Smiths, each with a job.
- [x] A second film stops the work and runs it backwards.
- [ ] The owner approves; then mark `animation`.

## Implementer report

- 33 s and 15 s. `going_up.py` has the hours of every piece, `make_going_up.py` the shade, films and GLB.
- Two small differences from the approved stages: the clay heaped in the tub is that of stage 1 throughout (up to 9 cm),
  and faces of the inner wall under the floor of stage 2, which nobody sees, are simplified.
- After stage 2 the work needed things no approved picture shows: two more platforms and a mast that grows. See README.
- 22,468 triangles at most at once, over the 15,000 of a finished building, only while it is built (Citadel: 38,400).
- One Smith more than in the approved stages: he brings the clay to the crane.
- Checked by eye, not measured: Smiths may pass through each other, poles or ladders for a moment.
- Rendered in Blender (Eevee) on the drawn battlefield. Not in Unreal.

## Review

Self-review by Claude on frames of both films; no independent reviewer ran.
