---
id: T350
title: Construction animation of the fortress Citadel, from the light model and its stages
status: review
implementer: claude
reviewer: claude
branch: claude/T350-citadel-construction
depends_on: [T318]
area: [art]
scope: [art/models/dwarves/citadel/**, content/art/dwarves/citadel/**, PROGRESS.md, tasks/T318-citadel-light-stages.md, tasks/T329-citadel-v2-stone.md, tasks/T350-citadel-construction.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Watch animation/construction v007 (VA07) in the Hub and approve or leave a note
---

## Goal

Owner (2026-12-25, Hub button "make the construction animation"): `animation/construction` for `dwarves/citadel`,
from empty ground to the finished building through the stages, in the game camera, driven by one progress number,
so it can stop at any moment and run backwards.

The owner approved the light model and both stages VA04 (T318), so the animation uses them. `animation/construction`
v006 (VA06) still shows the old clay Citadel.

## Acceptance checks

- [x] `fortress/verify_going_up.py` passes: empty ground at 0; at 0.30 and 0.56 the site is stage 1 and stage 2; at 1
  every face of the light model is in place and nothing of the site is left; no stone hangs over a missing one.
- [x] The film ends on the approved light model.
- [x] A second film stops the work and runs it backwards.
- [ ] The owner approves.

## Implementer report

- `fortress/going_up.py`, `make_going_up.py`, `run_going_up.sh`, `verify_going_up.py`; `light_shape.py` split into parts
  that can move, with the approved models unchanged number by number.
- All 35 checks pass. Two failed first and were fixed: the ring of the keep was open behind the other towers, and the
  boards of the scaffolding hung in the air after their posts had gone.
- 38,412 triangles in the mesh of the work, 33,543 at most at once: over the 15,000 of a finished building, as the clay one
  was (31,210). It is only there while the Citadel is built.
- Some Smiths run through each other in the first seconds. They are only in the film.
- Not tested in Unreal: the material there does not know the new kinds of the crane yet.
- The light model comes from `model/body` v006, while the owner has now approved v007.

## Review

Reviewed by the implementer against the frames of both films. No independent reviewer ran.
