---
id: T472
title: Sides and stages of the Dwarf Brewery
status: review
implementer: claude
reviewer: claude
branch: claude/T472-brewery-views
depends_on: [T468]
area: [art]
scope: [content/art/dwarves/brewery/**, art/concepts/dwarves/brewery/**, tasks/T468-brewery-concept.md, tasks/T472-brewery-views.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the sides and the two stages in the Hub; going on to the 3D model accepts them
---

## Goal

Owner request from the Hub Flow (2026-12-26): from the approved `concept/character` (VA02) the four
sides of the finished Brewery, then the foundation (stage 1) and the half-built building (stage 2),
each with `sheet.png`, `in-game.png` and four sides. Same footprint and wall material; the sides
match. Style Original (WBC2). Steps `views` and `construction`.

## Acceptance checks

- [x] `views/body`, `views/stage-1`, `views/stage-2`: front, left, back, right, 2048 px.
- [x] `concept/stage-1`, `concept/stage-2`: `sheet.png` and `in-game.png`.
- [x] `stages/check_sides.py`: sides match; stages on the footprint and inside the outline of the finished building, same clay.
- [x] One crane, stock in rows, every worker busy.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepted them; then mark `views` and `construction`.

## Implementer report

- Rendered in Blender from the solid of VA02, no image generator: the same pieces in all pictures.
  `stages/stages.py`, `render_all.sh`; what each stage has: "Sides and stages" in `wbc2-details.md`.
- `check_sides.py`: opposite sides mirrored 99.9 % or more; at most 0.03 % of a stage outside the finished outline; foot of the walls
  within 0.01 m; colour of the clay within 3 of 255.
- Barrels and rail are loose props: not in the sides, alone in `props.png` of `views/body`.
- Different from WBC2: in stage 1 the notches of the six windows are begun, and the turret of stage 2 is still low, as in its
  second picture; belt, timber ring and roofs of its third picture come after stage 2.
- Trestles pass the 14 m of the cells by 0.3 m at the left, a ladder those in front by 1.5 m; only while it is built.
- For the 3D stage: `raise_wall()` gives the walls of a stage a real inside and real openings; the finished building has none.

## Review

Self-review by Claude, looking at every picture; no independent reviewer ran.
