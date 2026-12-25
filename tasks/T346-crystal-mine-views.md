---
id: T346
title: Sides and stages of the Crystal Mine
status: review
implementer: claude
reviewer: claude
branch: claude/T346-crystal-mine-views
depends_on: [T341]
area: [art]
scope: [content/art/common/crystal-mine/**, art/concepts/common/crystal-mine/**, tasks/T341-crystal-mine-concept.md, tasks/T346-crystal-mine-views.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve or comment the sides and the two stages of the Crystal Mine in the Hub.
---

## Goal

Owner request from the Hub Flow (2026-12-25): from the approved `concept/character` (VA02) the
four sides of the finished mine, then the ruin (stage 1) and the half restored mine (stage 2),
each with `sheet.png`, `in-game.png` and four sides. Same footprint and materials; the sides
match. Steps `views` and `construction`.

## Acceptance checks

- [x] `views/body`, `views/stage-1`, `views/stage-2`: front, left, back, right, 2048 px.
- [x] `concept/stage-1`, `concept/stage-2`: `sheet.png` and `in-game.png`.
- [x] `check_views.py`: sides match, one ground line, foot and rubble on the same place in every
      stage, everything inside 10.4 m.
- [x] No builders, scaffolding, crane, emblem or people of the mine.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts them; then mark `views` and `construction`.

## Implementer report

- All pictures come from the solid of VA02 (`character.py`), rendered with Cycles; no image
  generator. `stages.py` makes the stages out of that same file, `render_stages.sh` draws all.
- The stone breaks along two rough faces into three pieces that fit each other. Foot, earth and
  rubble are not touched in any stage.
- Stage 1, ruin, after WBC2's razed mine (BRC0d): the stone broke at the neck and lies forward
  over the crystals and the crushed cart. Crystals are broken, the small keg is tipped over.
- Stage 2, half restored: the lower third of the stone stands on the foot, the piece with the sign
  waits upright at the right, the tip lies at the left. Crystals are about 60% grown, the cart stands
  on three wheels and is less than half full.
- Colour of the owner: grey in both stages, as in the Gold Mine (T342), because a razed mine comes
  back neutral (`content/mechanics/mine.json`). The owner accepted it there.
- Ours, not physics: the fallen stone also turned on its axis, so that the sign is seen from above.
- `left.png` is the mine's own left (front to the left of the picture), as Tripo wants.
- For the next step: the solid may be the high detail model instead of Tripo. The materials are
  Blender nodes and must be baked.

## Review

Self-review by Claude; no independent reviewer ran.
