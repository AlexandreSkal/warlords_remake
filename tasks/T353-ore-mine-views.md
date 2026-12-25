---
id: T353
title: Sides and stages of the Ore Mine
status: review
implementer: claude
reviewer: claude
branch: claude/T353-ore-mine-views
depends_on: [T343]
area: [art]
scope: [content/art/common/ore-mine/**, art/concepts/common/ore-mine/**, art/concepts/common/gold-mine/check_views.py, tasks/T343-ore-mine-concept.md, tasks/T353-ore-mine-views.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve or comment the sides and the two stages of the Ore Mine in the Hub.
---

## Goal

Owner request from the Hub Flow (2026-12-25): from the approved `concept/character` (VA02)
the four sides of the finished mine, then the ruin (stage 1) and the half restored mine
(stage 2), each with `sheet.png`, `in-game.png` and four sides. Same footprint and wall
material; the sides match. Steps `views` and `construction`.

## Acceptance checks

- [x] `views/body`, `views/stage-1`, `views/stage-2`: front, left, back, right, 2048 px.
- [x] `concept/stage-1`, `concept/stage-2`: `sheet.png` and `in-game.png`.
- [x] `check_views.py`: sides match; foot of the pyramid and vat on the same place in every stage.
- [x] No builders, scaffolding, crane, emblem or people of the mine.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts them; then mark `views` and `construction`.

## Implementer report

- All pictures come from the solid of VA02, `art/concepts/common/ore-mine/character.py`; its
  pieces now have names. `stages.py` takes the finished mine apart for a stage;
  `render_all.sh` makes every picture.
- Stage 1, ruin: three to five courses of the pyramid stand round a core of rubble; blocks,
  cap, tubes and gate stones fell by a physics simulation, kept in `ruin.json` so that every
  picture and the later animation show the same ruin. Vat broken at the rim, hoist fallen,
  cart on its side, tub broken, its metal run out and black with a dull glow in the cracks.
- Stage 2, half restored: six to eight courses, open above; the next blocks, the cap, the
  roller and the front pair of the hoist wait beside it; cart half full; the tub heats again.
- Colour of the owner: grey in both stages, as in the Gold Mine (T342).
- `left.png` is the mine's own left (front to the left of the picture), as Tripo wants; the
  crucible is at its own left.
- For the next step: the solid can be the high detail model instead of Tripo, as planned for
  the Gold Mine. The materials are Blender nodes and must be baked.

## Review

Self-review by Claude; no independent reviewer ran.
