---
id: T391
title: Sides and stages of the Gold Mine, level 3
status: review
implementer: claude
reviewer: claude
branch: claude/T391-gold-mine-level-3-sides
depends_on: [T375, T342]
area: [art]
scope: [content/art/common/gold-mine/**, art/concepts/common/gold-mine/**, tasks/T391-gold-mine-level-3-sides.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the sides, the ruin and the half restored stage of level 3 in the Hub and approve them or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-25): from the approved `concept/level-3` (VC01 of its slot), the
four sides of the finished level at the scale of `views/body`, then its ruin and its half restored stage,
each with `sheet.png`, `in-game.png` and four sides.

## Acceptance checks

- [x] `views/level-3`, `views/level-3-stage-1`, `views/level-3-stage-2`: front, left, back, right, with the
      pixels per metre and the ground line of `views/body`.
- [x] `concept/level-3-stage-1`, `concept/level-3-stage-2`: `sheet.png` and `in-game.png`.
- [x] `check_views.py <out> 12.6`: opposite sides mirror each other, feet and shaft never move.
- [x] No builders, scaffolding, crane, emblem or people of the mine; the owner's colour is grey in the stages.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] The owner approves them.

## Implementer report

- `render_level_sides.sh` makes every picture. `build_level.py` takes `3-1` and `3-2` for the stages;
  `stages_level.py` hides or lays down groups of the finished mine, as level 1 does.
- Sides: 2816 px for 15.4 m, the 183 px per metre of `views/body`; level 3 is 13.2 m high and does not fit its 11.2 m.
- Each post is two timbers in the stages, joined inside the middle deck (`post-fl`, `post-fl-up`), so that
  it can break and come back in lengths that fit the place.
- Ruin: feet, shaft, four stumps and the back of the lowest deck stand; the decks above hang or lean, both
  drums are down, three carts tipped over.
- Half restored: two storeys stand, the middle deck half laid, the back posts of the third one up; drums and
  coil wait as one spool where the third cart will be, so that cart is not there yet.
- Ground: finished 12.4 x 10.2 m, ruin 12.6 x 12.5 m, half restored 12.5 x 12.4 m. `mine.json` gives it 6 cells (12 m): look at the edges in Unreal.
- Guesses: the back and the left side, never seen in WBC2; the whole ruin and return of level 3.
- Fixed: the carts of `build_level.py` all got the group `cart8`; they are `cart1` to `cart3` now. The
  approved picture does not change.

## Review

Self-review by Claude; no independent reviewer ran.
