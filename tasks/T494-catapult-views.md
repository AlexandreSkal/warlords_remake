---
id: T494
title: Catapult parts and views
status: review
implementer: claude
reviewer: claude
branch: claude/T494-catapult-views
depends_on: [T486]
area: [art]
scope: [content/art/dwarves/asca/**, art/concepts/dwarves/asca/**, tasks/T494-catapult-views.md, tasks/T486-catapult-concept.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve the parts of the Catapult and their views in the Hub, or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-26): from `concept/character` v001 (VA02), the
body without gear, each piece alone and four sides of each. Steps `gear` and `views`. A
machine has no T-pose: it is split in moving parts (`art/pipeline/README.md`, section 2),
like the Ballista (T305).

## Acceptance checks

- [x] `concept/body` (the chassis) and the pieces `arm`, `weight`, `sling`, `ball`, `winch`,
      `wheel`, 2048 px.
- [x] Four sides of each in `views/`; `check_views.py` finds that they match.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts them; then mark `gear` and `views`.

## Implementer report

- No picture comes from an image generator: all are renders of the Blender solid of VA02
  (`build_machine.py`), so the sides match by construction. `render_parts.sh` makes
  them, `check_views.py` measures them: opposite outlines agree 99.9 % or more, heights differ 0.05 % at most.
- Split by what moves in the shot: `body` is the chassis with towers, caps and main axle;
  `arm` with the cross pin; `weight`, the counterweight with its hangers; `sling` with
  its cord; `ball`; `winch` with levers and discs; `wheel`, one for all four.
- `concept/body` also has the chassis from two corners and `machine-sides.png`, the whole
  machine from all sides.
- Faults that the parts alone showed, corrected in the solid: the winch was in loose
  pieces (now one axle, its discs turn in an open cradle on the beams); the hangers of
  the counterweight were open bent straps (now they close round the cross pin); light
  through the joints of the counterweight; a square dark stain on one of its boards;
  streaks on the inner face of the wheel. VA02 itself is not changed in the Hub.
- Ours, hidden in VA02 and unknown in WBC2: inner face of the wheels, axle stubs, cradles.
- Light on the parts is flatter than in VA02, so shadows are not read as shape.
- For the next step: the solid may serve as the high detail model, as for the Ballista;
  its materials are Blender nodes and must be baked.
- Still open from T486: blue only on the two caps, or also a blue winding on the arm (VB01).

## Review

Self-review by Claude, part by part against VA02; no independent reviewer ran.
