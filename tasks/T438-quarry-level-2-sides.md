---
id: T438
title: Sides and stages of the Quarry, level 2
status: review
implementer: claude
reviewer: claude
branch: claude/T438-quarry-level-2-sides
depends_on: [T432, T399]
area: [art]
scope: [content/art/common/quarry/**, art/concepts/common/quarry/**, tasks/T432-quarry-level-2.md, tasks/T438-quarry-level-2-sides.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the sides, the ruin and the half restored stage of the Quarry, level 2, in the Hub and approve them or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-26): from the approved `concept/level-2` (VA01 of its slot), the
four sides of the finished level at the scale of `views/body`, then its ruin and its half restored stage,
each with `sheet.png`, `in-game.png` and four sides.

## Acceptance checks

- [x] `views/level-2`, `views/level-2-stage-1`, `views/level-2-stage-2`: front, left, back, right, with the
      pixels per metre and the ground line of `views/body`.
- [x] `concept/level-2-stage-1`, `concept/level-2-stage-2`: `sheet.png` and `in-game.png`.
- [x] `check_views.py <work> 12`: opposite sides mirror each other, one ground line, foot and rubble never move.
- [x] No builders, scaffolding, crane, emblem or people of the quarry; the owner's colour is grey in the stages.
- [x] The stages of level 3 did not change (hash of every name, place and vertex, before and after).
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] The owner approves them.

## Implementer report

- `LEVEL=2 render_level_sides.sh` makes every picture; without `LEVEL` it makes level 3 as before.
  `stages_level.py` sees by the number of carts which level it has, and says where the pieces lie.
- Sides: 2309 px for 12.4 m, the 186 px per metre of `views/body`, as at level 3. Sizes: finished 10.2 x 8.2 m,
  ruin 10.9 x 9.2 m, half restored 10.1 x 8.2 m, inside the 6 cells (12 m) of `mine.json`.
- Ruin, 2.8 m high: the brow fills the cut; first cart upside down without a wheel and a board, second on its side
  with its stone poured out; ladders (one without a rung), kegs and signs lie where they fell.
- Half restored, 3.4 m high: cut half cleared, the ladder there without two rungs, the other whole; first cart whole
  with part of its stone, second on three wheels; signs up, a little crooked; two kegs still lie.
- Guesses: the back and the left side, never seen in WBC2; the whole ruin and return of level 2.
- Next stage: `make_mine.py`, `make_high.py` and `coming_back_level.py` in `art/models/common/quarry/` know
  levels 1 and 3 only.

## Review

Self-review by Claude; no independent reviewer ran.
