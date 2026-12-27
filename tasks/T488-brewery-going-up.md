---
id: T488
title: Construction animation of the Dwarf Brewery, from empty ground to the finished building
status: review
implementer: claude
reviewer: claude
branch: claude/T488-brewery-going-up
depends_on: [T478]
area: [art]
scope: [content/art/dwarves/brewery/**, art/models/dwarves/brewery/**, tasks/T478-brewery-3d.md, tasks/T488-brewery-going-up.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Watch both films in the Hub; go on to the game step there, or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-26): `animation/construction` for `dwarves/brewery`, from empty ground to the
finished building through its stages, in the game camera, driven by one progress number, so it can stop at any moment and
run backwards. Style Original (WBC2). Method of the Workshop (T449).

## Acceptance checks

- [x] `verify_going_up.py` passes: empty ground at 0; at 0.30, 0.56 and 1 the approved stages and light model; no jumps.
- [x] The film shows it in the game camera, with only Dwarven Smiths, each with a job.
- [x] A second film stops the work and runs it backwards.
- [ ] The owner accepts it; then mark `animation`.

## Implementer report

- 55 s (3 s of them the finished building) and 15.5 s.
- `going_up.py` has the hours of every piece, `make_going_up.py` the shade, films and GLB.
- 14,032 triangles at most at once (limit 15,000), 69,060 in the whole GLB.
- Not in an approved picture: the order of the work between the stages (ring of the roof pushed up a slipway, ball rolled
  up another one, barrels on sleds).
- Checked by eye, not measured: Smiths may pass through each other or a wall for a moment. In the second film one stands in
  the air for a moment while the scaffold of the tower is taken down. The Smiths are not in the GLB.
- Rendered in Blender (Eevee) on the meadow of the approved pictures. Not in Unreal.

## Review

Self-review by Claude on frames of both films; no independent reviewer ran.
