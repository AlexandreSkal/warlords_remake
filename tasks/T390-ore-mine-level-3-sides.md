---
id: T390
title: Sides and stages of the Ore Mine, level 3
status: review
implementer: claude
reviewer: claude
branch: claude/T390-ore-mine-level-3-sides
depends_on: [T385, T353]
area: [art]
scope: [content/art/common/ore-mine/**, art/concepts/common/ore-mine/**, tasks/T390-ore-mine-level-3-sides.md, tasks/T385-ore-mine-level-3.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the sides, the ruin and the half restored stage of level 3 in the Hub and approve them or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-25): from the approved `concept/level-3` (VA01), the four
sides of the finished level at the scale of `views/body`, then its ruin and its half restored
stage, each with `sheet.png`, `in-game.png` and four sides.

## Acceptance checks

- [x] `views/level-3`, `views/level-3-stage-1`, `views/level-3-stage-2`: front, left, back, right,
      with the pixels per metre and the ground line of `views/body`.
- [x] `concept/level-3-stage-1`, `concept/level-3-stage-2`: `sheet.png` and `in-game.png`.
- [x] `check_views.py <out> 12.2 foot vat`: opposite sides mirror each other, foot and vat never move,
      every stage fits the 6 cells (12 m).
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] The owner approves them.

## Implementer report

- `render_all.sh <out> <dwarf.glb> 1 10 3 3` makes every picture. `build_level.py` takes the stage as
  `character.py` does; `stages_level.py` adds what level 3 has more. The code both levels share was
  split into functions in `stages.py`; the stages of level 1 render the same (0.2 % of the pixels
  differ, render noise). `ruin-level-3.json` keeps how the pieces fell.
- Sides: 2418 px for 14.4 m, the 168 px per metre of `views/body`; level 3 does not fit its 12.2 m.
- Largest side 11.5 m (ruin), 11.6 m (half restored), 11.7 m (finished), inside the 12 m of the place.
- Guesses: the back and the left side, never seen in WBC2; the whole ruin and return of level 3.
- Fire is in the finished sides because the concept has it; in the game it should be an effect.

## Review

Self-review by Claude; no independent reviewer ran.
