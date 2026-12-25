---
id: T392
title: Sides of the five levels and construction stages of the Citadel, Original (WBC2) style
status: review
implementer: claude
reviewer: claude
branch: claude/T392-citadel-wbc2-sides
depends_on: [T376, T382]
area: [art]
scope: [content/art/dwarves/citadel-wbc2/**, art/concepts/dwarves/citadel-wbc2/**, art/concepts/dwarves/armory/stages/stages.py, tasks/T382-citadel-wbc2-levels.md, tasks/T392-citadel-wbc2-sides.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the sides, the foundation and the half-built stage of the clay Citadel in the Hub and approve them or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-25): from the approved `concept/character` (VA02) the four
sides of the finished Citadel, the foundation (stage 1) and the half-built building (stage 2), each
with `sheet.png`, `in-game.png` and four sides; then, from `concept/level-2` to `level-5`, the four
sides of each level at the scale of `views/body`. Style Original (WBC2).

## Acceptance checks

- [x] `views/body`, `views/stage-1`, `views/stage-2`, `views/level-2` to `level-5`: front, left, back, right, 2048 px.
- [x] `concept/stage-1`, `concept/stage-2`: `sheet.png` and `in-game.png`.
- [x] `stages/check_sides.py` passes: sides match, stages and levels stand on the same foot, all on the 16 m plot.
- [x] One crane, stock in rows, every worker busy; the walls end in their own clay.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] The owner accepts them; then mark `views` and `construction`.

## Implementer report

- Rendered in Blender from the solid of the approved concepts (`levels/levels.py`), no image generator.
  `stages/stages.py` cuts the finished surfaces at a height; `render_all.sh` runs all, level by level.
  Carpentry from the Armory's `stages.py`, which can now be imported; crane and Smiths from the Tower's.
- What each stage has, and what is a guess: "Sides and stages" in `wbc2-details.md`.
- `check_sides.py`: sides mirrored 100 %; stages have the outline of level 1 and its wall colour within
  4 of 255; each level covers at least 98 % of the outline of the one below; 15.96 x 15.52 m at most, with scaffold.
- The foundation has no porch yet: the check leaves out that strip (60 cm) in its left and right sides.
- Finished levels are straight on, stages from 30 degrees above, all at one scale (17.6 m wide).
- The battle pictures of the stages are taller than that of level 1, same camera, to hold the crane.
- Nothing in an existing level changed: none has to be redone.

## Review

Self-review by Claude, looking at the pictures; no independent reviewer ran.
