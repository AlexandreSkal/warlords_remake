---
id: T429
title: Sides and stages of the Dwarf Workshop
status: review
implementer: claude
reviewer: claude
branch: claude/T429-workshop-views
depends_on: [T422]
area: [art]
scope: [content/art/dwarves/workshop/**, art/concepts/dwarves/workshop/**, tasks/T422-workshop-concept.md, tasks/T429-workshop-views.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: accept or comment on the sides and stages of the Workshop in the Hub
---

## Goal

Owner request from the Hub Flow (2026-12-26): from the approved `concept/character` (VA02) the four
sides of the finished Workshop, then the foundation (stage 1) and the half-built building (stage 2),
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
- `check_sides.py`: opposite sides mirrored 99.9 % or more; at most 0.1 % of a stage outside the finished
  outline; colour of clay and foot within 5 of 255. The left side has no colour check, a chimney covers it; its outline has.
- The racks are loose props, as in the Armory: alone in `racks.png` of `views/body`.
- The Smiths have the size of the match since T420 (2.24 m in the art). The dwarves of VA02 and the Smiths of the
  Foundry still have 1.40 m, so they look smaller there.
- Different from WBC2: the chimneys of both stages are open pipes; their tops wait on the ground.
- Left in stage 2: trestles and ladders pass the 5 x 4 cells by up to 0.3 m.

## Review

Self-review by Claude, looking at every picture; no independent reviewer ran.
