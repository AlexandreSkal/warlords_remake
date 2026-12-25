---
id: T305
title: Dwarf Ballista parts and views
status: done
implementer: claude
reviewer: claude
branch: claude/T305-ballista-views
depends_on: [T301]
area: [art]
scope: [content/art/dwarves/ballista/**, art/concepts/dwarves/ballista/**, tasks/T305-ballista-views.md, tasks/T301-ballista-concept.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: null
owner_action: Approve the parts of the Ballista and their views in the Hub, or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-24): from `concept/character` v001
(VA02), the body without gear, each piece alone and four sides of each. Steps
`gear` and `views`. A machine has no T-pose: it is split in moving parts
(`art/pipeline/README.md`, section 2).

## Acceptance checks

- [x] `concept/body` (carriage) and the pieces `stock`, `bow`, `winch`, `wheel`,
      `bolt`, 2048 px, strict front.
- [x] Four sides of each in `views/`; `check_views.py` finds that they match.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [x] Owner accepted them (2026-12-24); `gear` and `views` marked.

## Implementer report

- Nothing was drawn by an image generator: all pictures come from the Blender solid
  of VA02 (`build_front.py`, now with named parts and four sides), so the sides
  match by construction. `render_parts.sh` makes them all (15 minutes without a
  GPU); `check_views.py` measured 99.3 % or more between opposite outlines.
- Split by what moves: `body` is the carriage; `stock` (with the lock), `bow` (with
  bindings and string), `winch`, `wheel` (one, for all four) and `bolt`. In WBC2 the
  stock does not move; it is apart because the cheeks hide it.
- `concept/body` also has the carriage from two corners and `machine-sides.png`, the
  whole machine from all sides.
- Visible change against VA02: from the front an iron axle now shows between the
  cheeks. Without it the stock hung in the air.
- Other faults that the new sides showed, corrected: ring loose behind the lock,
  string open in the middle, slits behind the straps, zigzag grain on the wheels, a
  hard seam on the treads. VA02 itself is not changed in the Hub.
- Ours, hidden in VA02 and unknown in WBC2: axle beams, the two beams under the
  cheeks, inner face of the wheels.
- Light on the parts is flatter than in VA02, for Tripo.
- For the next step: the solid may serve as the high detail model instead of Tripo,
  as with the Minotaur's flail; string and bolt are too thin for Tripo. The
  materials are Blender nodes and must be baked. The flow gives a machine no
  skeleton of its own yet: to be decided in step 7.

## Review

Self-review by Claude; no independent reviewer ran.
