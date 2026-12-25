---
id: T400
title: Sides and stages of the Crystal Mine, level 3
status: review
implementer: claude
reviewer: claude
branch: claude/T400-crystal-mine-level-3-sides
depends_on: [T396, T346]
area: [art]
scope: [content/art/common/crystal-mine/**, art/concepts/common/crystal-mine/**, tasks/T400-crystal-mine-level-3-sides.md, tasks/T396-crystal-mine-level-3.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the sides, the ruin and the half restored stage of level 3 in the Hub and approve them or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-25): from the approved `concept/level-3` (VA01), the four sides
of the finished level at the scale of `views/body`, then its ruin and its half restored stage, each with
`sheet.png`, `in-game.png` and four sides.

## Acceptance checks

- [x] `views/level-3`, `views/level-3-stage-1`, `views/level-3-stage-2`: front, left, back, right, with the
      pixels per metre and the ground line of `views/body`.
- [x] `concept/level-3-stage-1`, `concept/level-3-stage-2`: `sheet.png` and `in-game.png`.
- [x] `check_views.py <work> 12`: opposite sides mirror each other, one ground line, foot and rubble never
      move, every stage fits the 6 cells (12 m).
- [x] No builders, scaffolding, crane, emblem or people of the mine; the owner's colour is grey in the stages.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] The owner approves them.

## Implementer report

- `render_stages_level.sh` makes every picture. `stages_level.py` runs the code of the stages of level 1
  (`stages.py`) and adds the orange and the red crystals and their carts; `build_level.py` renders.
- Sides: 2276 px for 12.67 m, the 180 px per metre of `views/body`.
- Ruin: the stone broke at the neck and lies over the violet crystals and their cart, as at level 1. The
  orange cart lies on its side, away from the stone, its load before it; the red one lost its front wheels
  and its load ran out over the nose. All three groups are stumps, their points beside them.
- Half restored: lower third of the stone on the foot. The piece with the first sign waits at the left,
  where it hides no crystals from the camera of the game (at level 1 it waits at the right); the tip with
  the other two signs lies where the red cart will stand, so that cart is not there yet. Three groups half
  grown; violet cart on three wheels, orange one almost empty.
- Ground: finished 8.8 x 9.7 m, ruin 10.4 x 10.2 m, half restored 10.5 x 10.0 m, inside the 12 m of the place.
- Guesses: the back, never seen in WBC2; the whole ruin and return of level 3 (`BRC0d` shows only level 1).

## Review

Self-review by Claude; no independent reviewer ran.
