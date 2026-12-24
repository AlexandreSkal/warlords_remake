---
id: T293
title: Citadel sides and construction stages after the new concept
status: review
implementer: claude
reviewer: claude
branch: claude/T293-citadel-sides-stages
depends_on: [T247, T281]
area: [art]
scope: [art/concepts/dwarves/citadel/fortress/**, content/art/dwarves/citadel/**, PROGRESS.md, tasks/T293-citadel-sides-stages.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the four sides, the foundation and the half-built stage in the Hub and approve or leave a note
---

## Goal

Owner (2026-12-24, Hub button "make the sides and stages"): from the approved
`concept/character` v005 (VA06), the four sides of the finished building, then
the foundation and the half-built stage, each with its concept and four sides.
Same footprint and same wall material in all.

## How

- **Camera**: the sides look 30 degrees down, as in the owner's own set
  (`views/body` v003): straight on, the ring wall would hide the yard. `left` is the
  building's own left (the quarters), as Tripo expects: do not swap.
- **Finished sides** (`fortress/views/`): the front is the owner's picture of v004. Left,
  back and right are v003 with the dome and stone of that front
  (`side-*.txt`). The model drew the dome 17 % too wide at left and right:
  `same_roof.py` puts the roof of the back there and `seam.txt` cleans the joint.
- **Stages**: `fortress/construction.py` cuts the walls of `levels.py` at one height,
  so the plot cannot move. It renders the guides from the game camera and the four
  sides. Prompts in `fortress/stages/`.
- **Check**: `fortress/views/align.py` puts each side on its block guide (width,
  centre, lowest point) and prints how much of the outline fits.

