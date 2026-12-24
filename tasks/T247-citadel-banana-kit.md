---
id: T247
title: Citadel concepts and views made by the owner in Gemini
status: review
implementer: claude
reviewer: claude
branch: claude/T247-citadel-banana-kit
depends_on: [T236, T245]
area: [art]
scope: [art/concepts/dwarves/citadel/fortress/**, content/art/dwarves/citadel/**, art/models/dwarves/citadel/**, PROGRESS.md, tasks/T247-citadel-banana-kit.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Draw left and right of level 1 again (prompts in the chat and in fortress/banana), then send levels 2 to 5
---

## Goal

Owner (2026-12-24, chat): the owner generates the realistic Citadel in Gemini
(Nano Banana), concepts and views, with prompts and references from the agent.
**Pictures the owner sends are approved by sending them**: add them to the Hub,
mark them approved and start the model (Tripo) without asking again.

## Kit

`art/concepts/dwarves/citadel/fortress/banana/`: `prompts.md`, `style.jpg` (the
owner's picture: materials only) and, for each level, `level-N-concept.jpg` and
the guides `level-N-{front,left,back,right}.jpg` (`side-guides.sh`). `make_pdf.py`
joins everything in one PDF of 25 steps for Gemini (generated, not in git).

- The agent chose the shapes of levels v002, as recommended; the owner did not
  answer that question. In the owner's picture levels 3 and 4 look alike again.
- The views look 30 degrees down: straight on, the ring wall hides the yard.
  Tested in Tripo with level 1: the shapes come out right.
- `left` is the building's own left, as Tripo expects; do not swap.

## Done for level 1 (2026-12-24)

- `views/body` v003 (VA03): the owner's four sides, approved by sending them.
- `model/body` v002 (VA02), in review: Tripo HD v3.5, 997k triangles,
  task `01a2a925-8dd4-7a15-8750-a977ffba3781`. Compare with
  `art/models/dwarves/citadel/fortress/look.py` (turn -90).
- Fault: walls inside the yard are smooth below the hoops. A 3D run again would
  probably do the same; the light model gets real stone from scans instead.

## Second set for level 1 (2026-12-24)

The owner is sending everything again. `concept/character` v005 (VA06) is
approved. `views/body` v004 (VA04) is in review, not approved: left and right
show extra tall towers, bridges of level 2 and a diagonal angle, so they do not
fit front and back, and the model did not start. `levels.py` and the guides of
levels 1 to 3 now have the large dome of the concept, and the prompts of the
sides forbid diagonal views and extra towers. When left and right arrive: a new
version with the front and back of v004, approve, run Tripo. That replaces
`model/body` v002.

## Next

1. Light model of level 1: round shapes as in `levels.py`, stone from scans as in
   `paint.py`, domes, roof and iron baked from the Tripo model.
2. Left and right of level 1 again (see above).
3. Levels 2 to 5: concept and four sides from the owner, then a slot for each.
4. The steps marked done and `model/light`, stages and film are still the old
   Citadel, which stays in the game until the new one replaces it.

## Acceptance checks

- [x] Prompts and guides for five concepts and twenty views.
- [x] Four sides of level 1 in the Hub, approved.
- [x] Model of level 1 made, in review.
- [x] Concept of level 1, approved.
- [ ] Left and right of level 1; pictures of levels 2 to 5.

## Implementer report

No independent reviewer ran.

## Review
