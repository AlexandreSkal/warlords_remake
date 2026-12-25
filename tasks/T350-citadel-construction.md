---
id: T350
title: Construction animation of the fortress Citadel, from the light model and its stages
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T350-citadel-construction
depends_on: [T318]
area: [art]
scope: [art/models/dwarves/citadel/**, content/art/dwarves/citadel/**, PROGRESS.md, tasks/T350-citadel-construction.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Owner (2026-12-25, Hub button "make the construction animation"): `animation/construction` for `dwarves/citadel`,
from empty ground to the finished building through the stages, in the game camera, driven by one progress number,
so it can stop at any moment and run backwards.

The owner approved the light model and both stages VA04 (T318), so the animation uses them. `animation/construction`
v006 (VA06) still shows the old clay Citadel.

## Acceptance checks

- [ ] `fortress/verify_going_up.py` passes: empty ground at 0; at 0.30 and 0.56 the site is stage 1 and stage 2; at 1
  every face of the light model is in place and nothing of the site is left; no stone hangs over a missing one.
- [ ] The film ends on the approved light model.
- [ ] A second film stops the work and runs it backwards.
- [ ] The owner approves.
