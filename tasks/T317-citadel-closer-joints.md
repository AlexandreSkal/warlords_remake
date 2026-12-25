---
id: T317
title: Citadel high detail model with joints close to the stones and greyer stones
status: review
implementer: claude
reviewer: claude
branch: claude/T317-citadel-closer-joints
depends_on: [T315]
area: [art]
scope: [art/models/dwarves/citadel/**, content/art/dwarves/citadel/**, PROGRESS.md, tasks/T317-citadel-closer-joints.md, tasks/T315-citadel-concept-stone.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/body v006 (VA06) in the Hub and approve or leave a note
---

## Goal

Owner (2026-12-24, Hub button "new version of model/body", from v005): the joints and the bricks are too far apart in
colour; bring them closer, and make the bricks a little greyer. Change nothing else.

## Acceptance checks

- [x] Joints close in colour to the stones, still readable from the game camera.
- [x] Stones greyer: middle colour 100 94 79 before, 97 96 89 now (sRGB, `look_colors.py`).
- [x] Same shape: points and faces of the GLB identical to v005; `verify_high.py` passes.
- [x] New version of `model/body` in the Hub, in review.
- [ ] The owner approves.

## Implementer report

- `model/body` v006 (VA06). Changed: mean colours of stone and mortar, less yellow and green in the tone of each stone,
  lighter edges of the stones. The dressed stones of arches, windows and hearth went grey with the walls.
- Now greyer than the concept (96 90 72), on purpose.
- No independent reviewer ran.

Next, by the owner's button: mark `tripo` with `--author owner`, then the light model baked from v006.
