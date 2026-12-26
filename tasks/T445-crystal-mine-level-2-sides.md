---
id: T445
title: Sides and stages of the Crystal Mine, level 2
status: review
implementer: claude
reviewer: claude
branch: claude/T445-crystal-mine-level-2-sides
depends_on: [T440, T400]
area: [art]
scope: [content/art/common/crystal-mine/**, art/concepts/common/crystal-mine/**, art/models/common/crystal-mine/README.md, tasks/T440-crystal-mine-level-2.md, tasks/T445-crystal-mine-level-2-sides.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the sides, the ruin and the half restored stage of the Crystal Mine, level 2, in the Hub and approve them or ask for changes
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
- [x] No builders, scaffolding, crane, emblem or people of the mine; the owner's colour is grey in the stages.
- [x] The stages of level 3 keep their sizes to the centimetre (`SIZE` lines, before and after).
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] The owner approves them.

## Implementer report

- `render_stages_level.sh <3|2>` makes every picture; `stages_level.py` sees by the third cart which level it has.
- Sides: 2276 px for 12.67 m, the 180 px per metre of `views/body`, as at level 3.
- Sizes: finished 8.6 x 9.7 m, ruin 8.8 x 10.1 m, half restored 10.8 x 9.7 m, inside the 12 m of the place.
- Ruin, 3.1 m high: WBC2 has its own picture of it, `BRC1d`, and ours follows it: stone over the violet crystals and
  their cart, orange cart on its side with its load before it, stumps of both colours, barrels near their place.
- Half restored, 5.2 m high: lower third of the stone on the foot, the piece with the first sign and the tip wait at
  the left; both groups half grown, violet cart on three wheels, orange one almost empty.
- Guesses: the back, never seen in WBC2; the whole half restored stage.
- Found on the way: `BRC2d` is the razed level 3, which T400 did not know. There the red cart lies on its side; in our
  approved ruin of level 3 it stands on its nose. Level 3 was not changed and nothing in it has to be redone.
- Next stage: `make_mine.py`, `make_high.py` and `coming_back_level.py` in `art/models/common/crystal-mine/` were
  written for levels 1 and 3; check them for level 2.

## Review

Self-review by Claude; no independent reviewer ran.
