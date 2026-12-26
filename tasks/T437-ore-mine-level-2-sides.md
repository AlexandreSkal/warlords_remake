---
id: T437
title: Sides and stages of the Ore Mine, level 2
status: review
implementer: claude
reviewer: claude
branch: claude/T437-ore-mine-level-2-sides
depends_on: [T431, T390]
area: [art]
scope: [content/art/common/ore-mine/**, art/concepts/common/ore-mine/**, tasks/T437-ore-mine-level-2-sides.md, tasks/T431-ore-mine-level-2.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the four sides, the ruin and the half restored stage of the Ore Mine, level 2, in the Hub and approve them or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-26): from the approved `concept/level-2` (VA01), the four
sides of the finished level at the scale of `views/body`, then its ruin and its half restored
stage, each with `sheet.png`, `in-game.png` and four sides.

## Acceptance checks

- [x] `views/level-2`, `views/level-2-stage-1`, `views/level-2-stage-2`: front, left, back, right,
      with the pixels per metre and the ground line of `views/body`.
- [x] `concept/level-2-stage-1`, `concept/level-2-stage-2`: `sheet.png` and `in-game.png`.
- [x] `check_views.py <out> 12.2 foot vat`: opposite sides mirror each other, foot and vat never move,
      every stage has the size it may have.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] The owner approves them.

## Implementer report

- `render_all.sh <out> <Idle.glb> 1 10 2 2` makes every picture (two at a time: the PC went down with three beside an Unreal build). `stages_level.py` now takes level 2 apart
  too: low hoods, two carts, no bench. `ruin-level-2.json` keeps how the pieces fell.
- The code of level 3 only moved: its two stages, drawn again small, match the approved sheets
  (compared by eye and by a rough image match, not pixel by pixel). Nothing of level 3 must be redone.
- Guesses: the back and the left side, never seen in WBC2; the whole ruin and return of level 2.
- Largest side 11.5 m (ruin), 11.4 m (half restored), 11.7 m (finished), inside the 12 m of the place.
- Fire is in the finished sides because the concept has it; in the game it should be an effect.

## Review

Self-review by Claude; no independent reviewer ran.
