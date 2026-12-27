---
id: T518
title: Titan (Dwarf) pieces and views
status: review
implementer: claude
reviewer: claude
branch: claude/T518-titan-views
depends_on: [T513]
area: [art]
scope: [content/art/dwarves/atdx/**, art/concepts/dwarves/atdx/**, art/pipeline/styles/dwarves.md, tasks/T518-titan-views.md, tasks/T513-titan-concept.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Accept the pieces and views of the Titan in the Hub, and choose its size (the bearers at 1.40 m or the group at 5.6 m).
---

## Goal

Owner request from the Hub Flow (2026-12-27): from `concept/character` v001 (VA02), the T-pose
body without gear, each piece alone and the four sides of each. Steps `gear` and `views`.

## Acceptance checks

- [x] `concept/body` (the king) and `bearer` in T-pose, without gear; `helmet`, `hammer`, `shield`,
      `throne`, `standard` and `pole` alone; 2048 px, white.
- [x] Four sides of each in `views/`; `check_views.py` passes.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts them; then mark `gear` and `views`.

## Implementer report

- One bearer (four times in the group, mirrored for the other side), one shield (four), one pole (two).
- King, bearer, helmet: Codex ImageGen, prompts `views/*-prompt.txt` with `draw_character.sh`,
  then `finish_views.py` for one size. The right sides of king and bearer are the left ones mirrored
  and edited (no sash, no arm rings on that side); the right side of the helmet is mirrored.
- Throne, standard, pole, hammer, shield: Blender solid `views/build_parts.py`, rendered by
  `render_parts.sh`, so their sides match by construction. It can be the high detail model.
- **The front and the side of VA02 disagree**: the side draws platform, armrests and king up to 0.3 m
  higher. The pieces follow the front.
- **Size, open**: in VA02 a bearer is a third of the height of the group, so at 5.6 m he stands 1.83 m,
  not the 1.40 m of our dwarves that `wbc2-details.md` asks for. With bearers of 1.40 m the group is
  4.3 m high. Only a scale: the views serve both. T513 did not see it.
- Ours, not seen in the concept: the king's hair, his mantle closed over the back with a seam, his heels;
  the bearer's knot; the inside of the shield (two boards, strap, grip); the leather turns of the grip.
- Found by the check and corrected: the gold band of the helmet lay up to 3 % apart between the sides
  (`level` in `finish_views.py`; its ear boss became a little oval); the rim of the shield was burnt white.
- `check_views.py`: renders agree 99 % or more; front and back of king 90.8 %, bearer 96.1 %, helmet 91.5 % (limit 90 %).
- Known: a faint fine texture on hide, gold and tunic when enlarged; the hanging end of the king's sash is longer from the side and behind than from the front;
  the solid is plainer and cleaner than the drawn wood and iron of VA02.
- The domes must follow the upper arms in the rig, as on the Dwarf Lord; the king sits all the time.
- Still open from T512: the group does not fit the limits of one unit (6,000 triangles, 35 bones).

## Review

Self-review by Claude on enlarged pictures and `check_views.py`; no independent reviewer ran.
