---
id: T399
title: Sides and stages of the Quarry, level 3
status: review
implementer: claude
reviewer: claude
branch: claude/T399-quarry-level-3-sides
depends_on: [T393, T358]
area: [art]
scope: [tasks/T393-quarry-level-3.md, content/art/common/quarry/**, art/concepts/common/quarry/**, art/concepts/common/crystal-mine/check_views.py, tasks/T399-quarry-level-3-sides.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the sides, the ruin and the half restored stage of level 3 in the Hub and approve them or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-25): from the approved `concept/level-3` (VA01 of its slot), the
four sides of the finished level at the scale of `views/body`, then its ruin and its half restored stage,
each with `sheet.png`, `in-game.png` and four sides.

## Acceptance checks

- [x] `views/level-3`, `views/level-3-stage-1`, `views/level-3-stage-2`: front, left, back, right, with the
      pixels per metre and the ground line of `views/body`.
- [x] `concept/level-3-stage-1`, `concept/level-3-stage-2`: `sheet.png` and `in-game.png`.
- [x] `check_views.py <work> 12`: opposite sides mirror each other, one ground line, foot and rubble never move.
- [x] No builders, scaffolding, crane, emblem or people of the quarry; the owner's colour is grey in the stages.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] The owner approves them.

## Implementer report

- `render_level_sides.sh` makes every picture. `build_level.py` also makes the hidden hills of both stages
  (the approved finished hill does not change); `stages_level.py` runs the tools of `stages.py` and only says where pieces lie.
- Sides: 2309 px for 12.4 m, the 186 px per metre of `views/body`; level 3 does not fit in its 11 m. Sizes: finished 10.6 x 9.2 m, ruin 11.1 x 9.3 m, half restored 10.4 x 9.2 m, inside the 6 cells (12 m) of `mine.json`.
- Ruin, 3.2 m high: the brow fills the cut; first cart upside down, second on its side with its stone poured
  out, third crooked without two wheels; ladders, kegs and signs lie where they fell.
- Half restored, 4.3 m high: cut half cleared, ladders up (one without two rungs), one cart whole, one on
  three wheels, the third as in the ruin but empty; one sign still hangs head down on the boulder.
- Guesses: the back and the left side, never seen in WBC2; the whole ruin and return of level 3.
- `crystal-mine/check_views.py` takes the largest side as a second argument, the same change as in the Crystal Mine's level 3 task.

## Review

Self-review by Claude; no independent reviewer ran.
