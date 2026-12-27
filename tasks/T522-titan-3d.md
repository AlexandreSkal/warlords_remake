---
id: T522
title: Titan (Dwarf) in 3D, high detail and light models
status: review
implementer: claude
reviewer: claude
branch: claude/T522-titan-3d
depends_on: [T518]
area: [art]
scope: [content/art/dwarves/atdx/**, art/models/dwarves/atdx/light/**, art/models/dwarves/ballista/light/make_high.py, art/pipeline/README.md, tasks/T522-titan-3d.md, tasks/T518-titan-views.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Accept the 3D models of the Titan in the Hub, and choose its size (the bearers at 1.40 m or the group at 5.6 m).
---

## Goal

Owner request from the Hub Flow (2026-12-27): from the approved views, the high detail models in Tripo (art step 5),
then the light model inside the unit standard (art step 6).

## Acceptance checks

- [x] High detail of the eight pieces, compared with the views.
- [x] Light group of the same shape, at most 6,000 triangles with four bearers.
- [x] `verify.py` passes; the light group looks the same at game size.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts them; then mark `tripo` and `light`.

## Implementer report

- Tripo works again here: `curl` downloads pass (403 from T347 to T505, cause unknown). King, bearer and helmet are three
  multiview runs, one take each, about 120 credits by the reference table.
- Change from the request: throne, standard, pole, hammer and shield are the Blender solid of the approved views, exact,
  no credit spent.
- Light group 5,993 triangles: king 1,200, four bearers of 830, the rest 1,473. The limit of 6,000 holds without an
  exception, which T512 and T518 had left open. The 35 bones are still to be solved in step 7.
- `make_high.py` of the Ballista now also takes solids made with `solid.py`; the other machines were not baked again.
- Not seen in Unreal. Known faults, sizes and notes for step 7 in `art/models/dwarves/atdx/light/README.md`.

## Review

Self-review by Claude, by eye against views and concept and with `verify.py`; no independent reviewer ran.
