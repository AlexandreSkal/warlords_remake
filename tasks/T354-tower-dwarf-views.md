---
id: T354
title: Sides and stages of the Dwarf Tower
status: review
implementer: claude
reviewer: claude
branch: claude/T354-tower-dwarf-views
depends_on: [T340]
area: [art]
scope: [content/art/dwarves/tower-dwarf/**, art/concepts/dwarves/tower-dwarf/**, tasks/T340-tower-dwarf-concept.md, tasks/T354-tower-dwarf-views.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve or comment the four sides and the two construction stages of the Dwarf Tower in the Hub.
---

## Goal

Owner request from the Hub Flow (2026-12-25): from the approved `concept/character` (VA03)
the four sides of the finished tower, then the foundation (stage 1) and the half-built
tower (stage 2), each with `sheet.png`, `in-game.png` and four sides. Same footprint and
wall material; the sides match. Steps `views` and `construction`.

## Acceptance checks

- [x] `views/body`, `views/stage-1`, `views/stage-2`: front, left, back, right, 2048 px.
- [x] `concept/stage-1`, `concept/stage-2`: `sheet.png` and `in-game.png`.
- [x] `stages/check_sides.py`: sides match, outline and wall colour of the stages are those
      of the finished tower, everything of the building inside 6 x 6 m.
- [x] One crane, stock in rows, every worker busy; the wall ends in its own clay.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts them; then mark `views` and `construction`.

## Implementer report

- Rendered in Blender from the solid of VA03, no image generator: the same pieces in all
  pictures, so sides and stages match by construction. `character/tower.py` can now be
  imported (it still makes VA03); `stages/site.py` builds the stages, `render_all.sh` runs all.
- Stage 1, foundation: the clay foot about 1 m high, hollow, 0.52 m thick, its top in
  rammed layers, two timber shutters where the next layer is rammed. No band yet.
- Stage 2, half built (WBC2 second stage): foot, blue band, crown and windows of the lower
  storey, wall open at about 5 m, two lashed platforms, two ladders, half an upper floor.
- Site, only in the concepts: one treadwheel crane lifting a tub of clay, clay heap and trough,
  hewn posts, pale blocks; the next blue band, and in stage 2 the dome and four copper frames
  wait on the ground. They are the real parts of the tower. Dwarven Smiths with their own
  clips work; one walks in the wheel.
- `left.png` is the tower's own left (front to the left of the picture), as Tripo wants.
- The finished tower is seen straight on; the stages from 30 degrees above, as the Citadel,
  because straight on an open wall 1 m high shows nothing. Each stage has its own zoom.
- Crane and stock stand outside the 3 x 3 cells, as separate models, like the Citadel's.
- For the next step: the solid may be the high detail model instead of Tripo.

## Review

Self-review by Claude; no independent reviewer ran.
