---
id: T382
title: Final concept and levels 2 to 5 of the Citadel, Original (WBC2) style
status: review
implementer: claude
reviewer: claude
branch: claude/T382-citadel-wbc2-levels
depends_on: [T369, T372, T373]
area: [art]
scope: [content/art/dwarves/citadel-wbc2/**, art/concepts/dwarves/citadel-wbc2/**, tasks/T382-citadel-wbc2-levels.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the final concept and levels 2 to 5 of the clay Citadel in the Hub and approve them or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-25): refine option A (VA01) into `concept/character` and
raise levels 2 to 5 (`concept/level-2` to `level-5`) from it on the same plot, in the style `wbc2`.

## Acceptance checks

- [x] `wbc2-details.md` lists the parts of BKD1 to BKD4 and what is new at each level.
- [x] `concept/character` keeps all 26 parts of VA01, its size and wall detail.
- [x] `concept/level-2` to `level-5` have `sheet.png` and `in-game.png`, linked to `concept/character`.
- [x] The five side by side at one scale: each is told apart from above at once.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] The owner approves them.

## Implementer report

- Codex was at its daily image limit, so everything is rendered in Blender from the solid of VA01:
  `levels/levels.py` (one script, five levels), `levels/render_all.sh`, `levels/compare_levels.sh`.
- Level 1 against VA01: finer grain on the clay, clean edge of the roof disc, larger hammer, mottled
  pale frames. Shape and size unchanged: 16 m wide, 7.6 m high.
- Heights: level 2 7.6 m, 3 and 4 9.4 m, 5 14.6 m with its pole. All stay on the 16 m plot.
- All battle pictures have one camera and scale; that of level 5 is taller, to hold the pole.
- From level 2 on there are no banners (as in WBC2): the roof ring is the only team colour, and at
  level 5 the upper tower hides part of it.
- The back towers stand closer than in the sprite, which puts them outside the plot; from level 3 on
  the wings hide most of them from the game camera.
- Next stage: the four sides and the stages can come from the same solid; objects keep `o["part"]`.

## Review

Self-review by Claude, part by part against `wbc2-details.md`; no independent reviewer ran.
