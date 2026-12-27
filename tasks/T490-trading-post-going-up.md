---
id: T490
title: Construction animation of the Dwarf Trading Post, from empty ground to the finished building
status: review
implementer: claude
reviewer: claude
branch: claude/T490-trading-post-going-up
depends_on: [T480]
area: [art]
scope: [content/art/dwarves/trading-post/**, art/models/dwarves/trading-post/**, tasks/T480-trading-post-3d.md, tasks/T490-trading-post-going-up.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Watch animation/construction v001 (VA01) in the Hub and approve it, or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-26): `animation/construction` for `dwarves/trading-post`, from empty ground to
the finished building through its stages, in the game camera, driven by one progress number, so it can stop at any moment
and run backwards. Style Original (WBC2). Method of the Workshop (T449).

## Acceptance checks

- [x] `verify_going_up.py` passes: empty ground at 0; at 0.30, 0.56 and 1 the approved stages and light model; no jumps.
- [x] The film shows it in the game camera, with only Dwarven Smiths, each with a job.
- [x] A second film stops the work and runs it backwards.
- [ ] The owner accepts it; then the Hub marks `animation`.

## Implementer report

- 59 s (56 s of work and 3 s of the finished building) and 15.5 s.
- `going_up.py` has the hours of every piece, `make_going_up.py` the shade, films and GLB; notes in the README there.
- 14,605 triangles at most at once (limit 15,000), 75,273 in the whole GLB.
- Not in an approved picture: the order of the work between the stages, the hoist in the yard that lifts the dome and the
  chimneys, and the rafters and battens under the shingles.
- Checked by eye, not measured: Smiths may pass through each other or a thing for a moment and carry with a tool in the
  hand; the slabs of the path move by themselves.
- Rendered in Blender (Eevee) on the meadow of the approved pictures. Not in Unreal.

## Review

Self-review by Claude on frames of both films; no independent reviewer ran.
