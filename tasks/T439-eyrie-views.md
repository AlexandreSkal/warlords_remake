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

- [ ] `views/body`, `views/stage-1`, `views/stage-2`, `views/level-2`, `views/level-3`: front, left, back, right, 2048 px, one scale.
- [ ] `concept/stage-1`, `concept/stage-2`: `sheet.png` and `in-game.png`.
- [ ] `stages/check_sides.py`: sides match; stages inside the outline of the finished building; stones at the same place at all levels.
- [ ] One crane, stock in rows, every worker busy.
- [ ] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepted them; then mark `views` and `construction`.
