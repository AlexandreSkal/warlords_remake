---
id: T439
title: Sides and stages of the Dwarf Eyrie, sides of levels 2 and 3
status: review
implementer: claude
reviewer: claude
branch: claude/T439-eyrie-views
depends_on: [T428]
area: [art]
scope: [content/art/dwarves/eyrie/**, art/concepts/dwarves/eyrie/**, tasks/T428-eyrie-concept.md, tasks/T439-eyrie-views.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: accept or comment on the sides and stages of the Eyrie, and the sides of levels 2 and 3, in the Hub
---

## Goal

Owner request from the Hub Flow (2026-12-26): from the approved `concept/character` (VA02) the four sides of the
finished Eyrie, then foundation (stage 1) and half built (stage 2), each with `sheet.png`, `in-game.png` and four sides.
In the same run the four sides of levels 2 and 3, from their approved concepts, at the scale of `views/body`.
Same footprint and rock in all; the sides match. Style Original (WBC2).

## Acceptance checks

- [x] `views/body`, `views/stage-1`, `views/stage-2`, `views/level-2`, `views/level-3`: front, left, back, right, 2048 px, one scale.
- [x] `concept/stage-1`, `concept/stage-2`: `sheet.png` and `in-game.png`.
- [x] `stages/check_sides.py`: sides match; stages inside the outline of the finished building; stones at the same place at all levels.
- [x] One crane, stock in rows, every worker busy.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepted them; then mark `views` and `construction`.

## Implementer report

- Rendered in Blender from the solids of T428, no image generator: the same pieces in all pictures. `stages/stages.py`, `render_all.sh`;
  what each stage has: "Sides and stages" in `wbc2-details.md`.
- `check_sides.py` passes: opposite sides mirrored 100 %; at most 0.02 % of a stage outside the finished outline; colour of the
  crag within 4 of 255; at levels 2 and 3 91 % or more of the blue of the stones at the same pixels (a boulder hides a little on the left).
- The foundation is the whole crag, as in WBC2, where only the nest is missing: not a low foot as in the other buildings.
- Level 3: at the back the hood hangs free over the wedges and passes the 3 cells of the plot by 1.3 m, from about 3 m up. It
  follows the approved solid and is a guess; to settle before its 3D.
- Levels 2 and 3 did not change, so nothing above has to be redone.

## Review

Self-review by Claude, looking at every picture; no independent reviewer ran.
