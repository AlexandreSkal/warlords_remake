---
id: T485
title: Sides and stages of the Dwarf College
status: review
implementer: claude
reviewer: claude
branch: claude/T485-college-views
depends_on: [T482]
area: [art]
scope: [content/art/dwarves/college/**, art/concepts/dwarves/college/**, tasks/T482-college-concept.md, tasks/T485-college-views.md, PROGRESS.md]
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
sides of the finished College, then the foundation (stage 1) and the half-built building (stage 2),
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
- `check_sides.py`: opposite sides mirrored 99.8 % or more; at most 0.09 % of a stage outside the finished outline;
  its foot within 0.02 m; colour of the clay within 1 of 255. The door and its frame are left out of the comparison of
  the stages: they are only set after stage 2.
- Rails are loose props, as in the Brewery: not in the sides, alone in `props.png` of `views/body`.
- Different from WBC2: in stage 1 the way in is already open; the tower of stage 2 keeps the finished line, WBC2 draws it slimmer.
- Ends of the scaffold poles pass the 8 m of the cells by 0.3 m on each side; only while it is built.
- Still open from T482: a blue band at the waist. `back` and `right` show only the edge of the blue frame.
- For the 3D stage: `raise_wall()` gives the walls of a stage a real inside and real openings; the finished building has none.

## Review

Self-review by Claude, looking at every picture; no independent reviewer ran.
