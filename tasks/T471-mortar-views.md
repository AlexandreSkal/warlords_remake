---
id: T471
title: Sides and stages of the Dwarf Mortar
status: review
implementer: claude
reviewer: claude
branch: claude/T471-mortar-views
depends_on: [T469]
area: [art]
scope: [content/art/dwarves/mortar/**, art/concepts/dwarves/mortar/**, tasks/T469-mortar-concept.md, tasks/T471-mortar-views.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the sides and the two stages in the Hub; go on to the 3D model there, or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-26): from the approved `concept/character` (VA02) the four
sides of the finished Mortar, then the foundation (stage 1) and the half-built machine (stage 2),
each with `sheet.png`, `in-game.png` and four sides. Same footprint and materials; the sides
match. Style Original (WBC2). Steps `views` and `construction`.

## Acceptance checks

- [x] `views/body`, `views/stage-1`, `views/stage-2`: front, left, back, right, 2048 px.
- [x] `concept/stage-1`, `concept/stage-2`: `sheet.png` and `in-game.png`.
- [x] `stages/check_sides.py`: sides match; same footprint; stages inside the outline of the finished machine, same materials.
- [x] One crane, stock in rows, every worker busy.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepted them; then mark `views` and `construction`.

## Implementer report

- Rendered in Blender from the solid of VA02, no image generator: the same pieces in all pictures.
  `stages/stages.py`, `render_all.sh`; what each stage has: "Sides and stages" in `wbc2-details.md`.
- `check_sides.py`: opposite sides mirrored 100 %; footprint of the stages 0.00 m off; at most 0.03 % of a stage outside the
  finished outline; wood and iron within 2 of 255.
- Style `wbc2`: the machine has no clay wall, as approved in VA02. The bed of clay in the bowl (brown in WBC2) is the only clay.
- Different from WBC2: the furnace grows through both stages instead of appearing whole at the end; the brackets have an open seat.
- Timber stays inside the 4 x 3 cells but for up to 0.5 m at front and back; the machine itself passes them by 0.3 m there.
- The turned iron had a hairline where it closes at the back. `weld()` in `stages.py` takes it away but for a trace seen only at full
  size; do the same in the high detail model, where the surface itself should close.
- `racks.png` and other props: none, the Mortar has no loose props.

## Review

Self-review by Claude, looking at every kind of picture; no independent reviewer ran.
