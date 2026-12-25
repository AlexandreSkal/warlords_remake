---
id: T376
title: Sides and stages of the Dwarf Armory
status: review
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
waiting_on: owner
owner_action: Look at the sides and the two stages of the Armory in the Hub; accept them or comment.
---

## Goal

Owner request from the Hub Flow (2026-12-25): from the approved `concept/character` (VA02)
the four sides of the finished Armory, then the foundation (stage 1) and the half-built
building (stage 2), each with `sheet.png`, `in-game.png` and four sides. Same footprint and
wall material; the sides match. Style Original (WBC2). Steps `views` and `construction`.

## Acceptance checks

- [x] `views/body`, `views/stage-1`, `views/stage-2`: front, left, back, right, 2048 px.
- [x] `concept/stage-1`, `concept/stage-2`: `sheet.png` and `in-game.png`.
- [x] `stages/check_sides.py`: sides match, outline and wall colour of the stages are those
      of the finished building, everything of the building inside its 6 x 6 cells (12 m).
- [x] One crane, stock in rows, every worker busy; the walls end in their own clay.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepted them; then mark `views` and `construction`.

## Implementer report

- Rendered in Blender from the solid of VA02, no image generator: the same pieces in all
  pictures. `stages/stages.py` cuts the finished surfaces at a height; `render_all.sh` runs all.
  Crane, shutters and Smiths come from the Tower's `stages/site.py`, which can now be imported.
- What each stage has: "Sides and stages" in `art/concepts/dwarves/armory/wbc2-details.md`.
- `check_sides.py`: sides mirrored 100 %; outline of the stages 99.5 to 100 % of the finished
  building, wall colour within 3 of 255; 11.24 x 11.78 m with scaffolding. As in VA02, the ramp
  ends 16 cm past the 12 m of cells.
- One correction to VA02: the outer edge of the buttresses hung 7 cm above the ground.
- The weapon racks are loose props (building standard): out of the four sides, alone in `racks.png`.
- The finished building is seen straight on; the stages from 30 degrees above, all at one scale.
- `left.png` is the building's own left (front to the left of the picture), as Tripo wants.

## Review

Self-review by Claude, looking at every picture; no independent reviewer ran.
