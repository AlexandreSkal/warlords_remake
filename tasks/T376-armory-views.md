---
id: T376
title: Sides and stages of the Dwarf Armory
status: in_progress
implementer: claude
reviewer: claude
branch: claude/T376-armory-views
depends_on: [T366]
area: [art]
scope: [content/art/dwarves/armory/**, art/concepts/dwarves/armory/**, art/concepts/dwarves/tower-dwarf/stages/site.py, tasks/T366-armory-concept.md, tasks/T376-armory-views.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Owner request from the Hub Flow (2026-12-25): from the approved `concept/character` (VA02)
the four sides of the finished Armory, then the foundation (stage 1) and the half-built
building (stage 2), each with `sheet.png`, `in-game.png` and four sides. Same footprint and
wall material; the sides match. Style Original (WBC2). Steps `views` and `construction`.

## Acceptance checks

- [ ] `views/body`, `views/stage-1`, `views/stage-2`: front, left, back, right, 2048 px.
- [ ] `concept/stage-1`, `concept/stage-2`: `sheet.png` and `in-game.png`.
- [ ] `stages/check_sides.py`: sides match, outline and wall colour of the stages are those
      of the finished building, everything of the building inside its 6 x 6 cells (12 m).
- [ ] One crane, stock in rows, every worker busy; the walls end in their own clay.
- [ ] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepted them.
