---
id: T281
title: Citadel levels 1 to 5 in the look of the new concept
status: review
implementer: claude
reviewer: claude
branch: claude/T281-citadel-levels-realistic
depends_on: [T245, T247]
area: [art]
scope: [art/concepts/dwarves/citadel/fortress/levels/**, content/art/dwarves/citadel/**, PROGRESS.md, tasks/T281-citadel-levels-realistic.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the five levels, VA03 of concept/levels, and approve or leave a note
---

## Goal

Owner (2026-12-24, Hub button on `concept/levels` v002): "Refaca as views com
base no nosso Novo concept". The slot holds the pictures of the five levels, so
these were redrawn in the look of `concept/character` v005 (VA06). The four
sides (`views/body`) were not touched.

## How

Prompts in `art/concepts/dwarves/citadel/fortress/levels/`, each sent as
`common.txt` + (`upgrade.txt`) + `level-N.txt` to `codex exec` in a scratch folder.

1. Level 1: v005 at 1425 px wide, at +264+250 on a grey 1920 x 1080 canvas (it
   then lies on the blocks), widened by `level-1.txt`; `base.sh` puts the
   owner's pixels back.
2. Levels 2 and 4 from level 1, 3 from 2, 5 from 4. Second reference:
   `fortress/banana/level-N-concept.jpg`, the shapes of v002.
3. Level 1 resized to 1672 x 941 and cropped 1493x840+99+86, so its ring wall is
   as wide as in the others; `sheet.sh` joins the five.

## Acceptance checks

- [x] Level 1 is the approved concept, not a new drawing.
- [x] Levels 2 to 5 have the towers, ways and domes of v002, each its own outline.
- [x] Same plot in all five (ring wall about 2 % narrower in level 5).
- [x] v003 in the Hub, in review, closes the owner's note.
- [ ] The owner approves.

## Implementer report

Known faults: in 2 to 5 the building is about 12 % larger against the dwarves
than in the concept; the drum of level 5 has no windows; 1672 x 941, below the
2048 of the rules, enough to choose a design. The first drawing of level 5 was
7 % too narrow and was made again. No independent reviewer ran.

Next: the four sides of each level, from these pictures and the side guides in
`fortress/banana/`. They can now be drawn with Codex.

## Review

Waits for the owner.
