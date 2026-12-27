---
id: T498
title: Construction animation of the Dwarf College, from empty ground to the finished building
status: review
implementer: claude
reviewer: claude
branch: claude/T498-college-going-up
depends_on: [T487]
area: [art]
scope: [content/art/dwarves/college/**, art/models/dwarves/college/**, tasks/T487-college-3d.md, tasks/T498-college-going-up.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve animation/construction in the Hub, or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-26): `animation/construction` for `dwarves/college`, from empty ground to
the finished building through its stages, in the game camera, driven by one progress number, so it can stop at any moment
and run backwards. Style Original (WBC2). Method of the Brewery (T488).

## Acceptance checks

- [x] `verify_going_up.py` passes: empty ground at 0; at 0.30, 0.56 and 1 the approved stages and light model; no jumps.
- [x] The film shows it in the game camera, with only Dwarven Smiths, each with a job.
- [x] A second film stops the work and runs it backwards.
- [ ] The owner accepts it; then the Hub marks `animation`.

## Implementer report

- 61 s (58 s of work and 3 s of the finished building) and 15.5 s.
- `going_up.py` has the hours of every piece, `make_going_up.py` the shade, films and GLB; notes in the README there.
- 14,932 triangles at most at once (limit 15,000), 99,392 in the whole GLB.
- Not in an approved picture: the order of the work between the stages, the crane that grows by 4.4 m after stage 2, the
  two upper decks, the small domes piled on a sled and the great dome lifted whole.
- Checked by eye, not measured: Smiths may pass through each other or a thing for a moment.
- Rendered in Blender (Eevee) on the meadow of the approved pictures. Not in Unreal.

## Review

Self-review by Claude on frames of both films; no independent reviewer ran.
