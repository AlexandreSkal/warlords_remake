---
id: T423
title: Sides and stages of the Gold Mine, level 2
status: review
implementer: claude
reviewer: claude
branch: claude/T423-gold-mine-level-2-sides
depends_on: [T375, T391]
area: [art]
scope: [content/art/common/gold-mine/**, art/concepts/common/gold-mine/**, tasks/T423-gold-mine-level-2-sides.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the sides, the ruin and the half restored stage of the Gold Mine, level 2, in the Hub and approve them or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-25): from the approved `concept/level-2` (VC01 of its slot), the
four sides of the finished level at the scale of `views/body`, then its ruin and its half restored stage,
each with `sheet.png`, `in-game.png` and four sides.

## Acceptance checks

- [x] `views/level-2`, `views/level-2-stage-1`, `views/level-2-stage-2`: front, left, back, right, with the
      pixels per metre and the ground line of `views/body`.
- [x] `concept/level-2-stage-1`, `concept/level-2-stage-2`: `sheet.png` and `in-game.png`.
- [x] `check_views.py <out> 12.3`: opposite sides mirror each other, feet and shaft never move.
- [x] No builders, scaffolding, crane, emblem or people of the mine; the owner's colour is grey in the stages.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] The owner approves them.

## Implementer report

- `render_level_sides.sh <textures> <out> 2 <idle.glb> <walk.glb>` makes every picture; it now takes the level (2 or 3).
  `build_level.py` takes `2-1` and `2-2`; `stages_level_2.py` takes the finished mine apart, with the helpers of `stages_level.py`.
- Level 3 and the finished level 2 did not change: every vertex, name and place is that of `main` (hash of the scenes compared).
- Sides: 2432 px for 13.3 m, the 183 px per metre of `views/body`; level 2 is 10.4 m high and does not fit its 11.2 m.
- Each post is two timbers in the stages, joined inside the lower deck (`post-fl`, `post-fl-up`), as at level 3.
- Ruin: the lower deck broke in two halves that slope opposite ways over the four stumps, open over the shaft.
- Half restored: the lower storey, its deck half laid, and the back posts of the upper one with a beam on their heads (`rim-b`,
  that later moves out to the edge of the platform). The second cart is not there yet: the spool has its place.
- Ground: finished 11.4 x 9.4 m, ruin 12.2 x 11.7 m, half restored 12.0 x 11.4 m; its place is 6 cells (12 m).
- Guesses: the back and the left side, never seen in WBC2; the whole ruin and return (`BRG1d` shows a damaged mine, not a razed one).
- Next stage: `make_mine.py`, `make_high.py`, `game.py` in `art/models/common/gold-mine/` choose their script by `LEVEL == 3`; they need level 2.

## Review

Self-review by Claude; no independent reviewer ran.
