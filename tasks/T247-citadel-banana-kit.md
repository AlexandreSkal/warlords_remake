---
id: T247
title: Citadel concepts and views made by the owner in Gemini
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T247-citadel-banana-kit
depends_on: [T236, T245]
area: [art]
scope: [art/concepts/dwarves/citadel/fortress/**, content/art/dwarves/citadel/**, art/models/dwarves/citadel/**, PROGRESS.md, tasks/T247-citadel-banana-kit.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Generate the pictures with the kit in fortress/banana and send them in the chat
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
  Not tested in Tripo yet, so try level 1 before the views of 2 to 5.
- `left` is the building's own left, as Tripo expects; do not swap.

## Next

1. The pictures arrive: check size (views 2048 square or upscale), white
   background, that the four sides agree; tell the owner about a real fault.
2. Add them to the Hub (level 1: `concept/character`, `views/body`), approve.
3. Tripo multi-view for level 1; judge it before the other levels.

## Acceptance checks

- [x] Prompts and guides for five concepts and twenty views.
- [ ] Pictures of the owner in the Hub, approved.
- [ ] Model of level 1 started.

## Implementer report

No independent reviewer ran.

## Review
