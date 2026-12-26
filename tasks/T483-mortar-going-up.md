---
id: T483
title: Construction animation of the Dwarf Mortar, from empty ground to the finished machine
status: review
implementer: claude
reviewer: claude
branch: claude/T483-mortar-going-up
depends_on: [T479]
area: [art]
scope: [content/art/dwarves/mortar/**, art/models/dwarves/mortar/**, tasks/T479-mortar-3d.md, tasks/T483-mortar-going-up.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Watch both films in the Hub; go on to the game step there, or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-26): `animation/construction` for `dwarves/mortar`, from empty ground to the
finished building through its stages, in the game camera, driven by one progress number, so it can stop at any moment and
run backwards. Style Original (WBC2). Method of the Workshop (T449).

## Acceptance checks

- [x] `verify_going_up.py` passes: empty ground at 0; at 0.30, 0.56 and 1 the approved stages and light model; no jumps.
- [x] The film shows it in the game camera, with only Dwarven Smiths, each with a job.
- [x] A second film stops the work and runs it backwards.
- [ ] The owner accepts it; then mark `animation`.

## Implementer report

- 55 s and 15.5 s.
- `going_up.py` has the hours of every piece, `make_going_up.py` the shade, films and GLB. Unlike the other buildings the
  crane follows a table, since each of its six loads is another one.
- 13,822 triangles at most at once (limit 15,000), 78,098 in the whole GLB.
- Not in an approved picture: the order of the work between the stages (sled, slipway, hoses on poles, sheets).
- Checked by eye, not measured: Smiths may pass through each other or the mantle for a moment, carry with a tool in the
  hand, and the far hoses are set up mostly hidden behind the machine.
- Rendered in Blender (Eevee) on the meadow of the approved pictures. Not in Unreal.

## Review

Self-review by Claude on frames of both films; no independent reviewer ran.
