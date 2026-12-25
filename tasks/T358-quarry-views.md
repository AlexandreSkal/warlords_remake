---
id: T358
title: Sides and stages of the Quarry
status: review
implementer: claude
reviewer: claude
branch: claude/T358-quarry-views
depends_on: [T344]
area: [art]
scope: [content/art/common/quarry/**, art/concepts/common/quarry/**, tasks/T344-quarry-concept.md, tasks/T358-quarry-views.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve or comment the sides and the two stages of the Quarry in the Hub.
---

## Goal

Owner request from the Hub Flow (2026-12-25): from the approved `concept/character` (VA02) the
four sides of the finished quarry, then the ruin (stage 1) and the half restored quarry (stage 2),
each with `sheet.png`, `in-game.png` and four sides. Same footprint and materials; the sides
match. Steps `views` and `construction`.

## Acceptance checks

- [x] `views/body`, `views/stage-1`, `views/stage-2`: front, left, back, right, 2048 px.
- [x] `concept/stage-1`, `concept/stage-2`: `sheet.png` and `in-game.png`.
- [x] `../crystal-mine/check_views.py`: sides match, one ground line, loose stone on the same place in
      every stage, everything inside 10.4 m.
- [x] No builders, scaffolding, crane, emblem or people of the quarry.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts them; then mark `views` and `construction`.

## Implementer report

- All pictures come from the solid of VA02, rendered with Cycles; no image generator.
  `character.py` also makes the hill of each stage: same mound and foot, lower brow, fallen rock
  in the cut. `stages.py` moves the other pieces; `render_stages.sh` draws all.
- Boulders, skirt and small stone round the hill are not touched in any stage.
- Stage 1, ruin, after the damaged quarry of WBC2 (BRS0d): the brow came down and fills the cut,
  the cart lies upside down with its stone around it, one wheel and one board off, the ladder and
  the two kegs lie on the ground, the sign fell back on the skirt.
- Stage 2, half restored: the hill higher, the cut half cleared, the ladder up without two rungs,
  the cart on three wheels with little stone, the large keg up, the sign up but crooked.
- Colour of the owner: grey in both stages, as in the other three mines.
- `left.png` is the quarry's own left (front to the left of the picture), as Tripo wants.
- For the next step: the solid may be the high detail model instead of Tripo. The materials are
  Blender nodes and must be baked.

## Review

Self-review by Claude; no independent reviewer ran.
