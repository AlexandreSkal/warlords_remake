---
id: T470
title: Sides and stages of the Dwarf Trading Post
status: review
implementer: claude
reviewer: claude
branch: claude/T470-trading-post-views
depends_on: [T462]
area: [art]
scope: [content/art/dwarves/trading-post/**, art/concepts/dwarves/trading-post/**, tasks/T462-trading-post-concept.md, tasks/T470-trading-post-views.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve views/body and both stages (concept and views) in the Hub, or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-26): from the approved `concept/character` (VA02) the four
sides of the finished Trading Post, then the foundation (stage 1) and the half-built building (stage 2),
each with `sheet.png`, `in-game.png` and four sides. Same footprint and wall material; the sides
match. Style Original (WBC2). Steps `views` and `construction`.

## Acceptance checks

- [x] `views/body`, `views/stage-1`, `views/stage-2`: front, left, back, right, 2048 px.
- [x] `concept/stage-1`, `concept/stage-2`: `sheet.png` and `in-game.png`.
- [x] `stages/check_sides.py`: sides match; stages inside the outline of the finished building, same clay.
- [x] One crane, stock in rows, every worker busy.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepted them; then mark `views` and `construction`.

## Implementer report

- Rendered in Blender from the solid of VA02, no image generator: the same pieces in all pictures.
  `stages/stages.py`, `render_all.sh`; what each stage has: "Sides and stages" in `wbc2-details.md`.
- `check_sides.py`: opposite sides mirrored 99.8 % or more; at most 0.1 % of a stage outside the finished
  outline; clay within 6 of 255.
- The wares belong to the plot and stay in the sides; they hide door and windows, so `views/body` also has
  `front-clear.png` and `yard.png`.
- Different from WBC2: the foot of the turret is there from stage 1, and the door of stage 2 is an open arch on its centring, not bricked up.
- For the 3D: the finished solid has closed walls behind the door; the stages have thickness, inside and a real opening.
- Finished: 17.9 x 16.7 m, eaves pass the 18 x 16 m of cells by about 0.35 m, as in VA02. Scaffolding stays inside.

## Review

Self-review by Claude, looking at every picture; no independent reviewer ran.
