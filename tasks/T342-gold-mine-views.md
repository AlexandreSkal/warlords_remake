---
id: T342
title: Sides and stages of the Gold Mine
status: review
implementer: claude
reviewer: claude
branch: claude/T342-gold-mine-views
depends_on: [T331]
area: [art]
scope: [content/art/common/gold-mine/**, content/art/common/style.json, art/concepts/common/gold-mine/**, art/concepts/common/solid.py, tasks/T331-gold-mine-concept.md, tasks/T342-gold-mine-views.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve or comment the sides and the two stages of the Gold Mine in the Hub.
---

## Goal

Owner request from the Hub Flow (2026-12-25): from the approved `concept/character`
(VC02) the four sides of the finished mine, then the ruin (stage 1) and the half restored
mine (stage 2), each with `sheet.png`, `in-game.png` and four sides. Same footprint and
materials; the sides match. Steps `views` and `construction`.

## Acceptance checks

- [x] `views/body`, `views/stage-1`, `views/stage-2`: front, left, back, right, 2048 px.
- [x] `concept/stage-1`, `concept/stage-2`: `sheet.png` and `in-game.png`.
- [x] `check_views.py`: sides match, feet and shaft on the same place in every stage,
      everything inside 10.4 m.
- [x] No builders, scaffolding, crane, emblem or people of the mine.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts them; then mark `views` and `construction`.

## Implementer report

- No image generator was used: Codex and Antigravity are at their limits, and an open
  frame comes back wrong from them (T305, T311). The mine is a Blender solid,
  `art/concepts/common/gold-mine/build_mine.py`, made part by part from the list in
  `character-prompt.txt` in the sizes of `scale/blockout.py`. All pictures come from it.
- `art/concepts/common/solid.py` holds materials and shapes for the other mines too.
- The stages are the same pieces hidden, broken or laid down (`lay`, `broken`), so the
  animation can bring them back by moving them.
- Stage 1, ruin: four stone feet and shaft in place, corner posts broken at four heights,
  left half of the platform hanging down to the floor, one drum against the front and one
  over the shaft, the cart tipped over, a few nuggets, the heap slumped.
- Stage 2, half restored: posts and lower floor stand, platform half laid, back winding
  frame up; drums, axle and coil wait as one spool at the right, the front beam behind.
- Colour of the owner: grey in both stages, because a razed mine comes back neutral
  (`content/mechanics/mine.json`). Ours, for the owner to confirm.
- Against VC02: the rope hangs at the back end of the coil and the bucket under it, off
  the middle, because a rope leaves a drum at its side. Wood is a little darker and less
  drawn, as a render is.
- `left.png` is the mine's own left (front to the left of the picture), as Tripo wants;
  the heap is at its own right.
- `content/art/common/style.json` written from VC02, as T331 asked.
- For the next step: the solid may be the high detail model instead of Tripo, as with the
  Ballista. The materials are Blender nodes and must be baked.
- Not in git: the textures (Poly Haven, CC0), named in `solid.py` and `ground.py`.

## Review

Self-review by Claude; no independent reviewer ran.
