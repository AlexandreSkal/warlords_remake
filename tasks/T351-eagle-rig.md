---
id: T351
title: Join the Eagle and give it a skeleton of its own
status: review
implementer: claude
reviewer: claude
branch: claude/T351-eagle-rig
depends_on: [T345]
area: [art]
scope: [art/models/dwarves/aaeg/rig/**, content/art/dwarves/aaeg/**, art/pipeline/README.md, tasks/T345-eagle-3d.md, tasks/T351-eagle-rig.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Accept the joined Eagle and its bones in the Hub, or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-25): art step 7. Body, wings and tail in one
mesh with one texture set, with bones.

## Acceptance checks

- [x] One mesh, one material, at most 6,000 triangles, 2048 px colour.
- [x] `root` on top, at most 35 bones; wings, tail, head, legs and claws can move.
- [x] Every part where the accepted light model has it.
- [x] `verify.py` passes on the blend and on the exported FBX.
- [x] Six poses looked at from the game camera, the wing roots also close up.
- [x] `model/assembled` and `rig/body` in the Hub as review.
- [ ] Owner accepts them; then mark `blender`.

## Implementer report

- 5,976 triangles, 4,496 points, one material, 24 bones. No Tripo credits. `verify.py` passes.
- Change from the request: not the shared skeleton. It is a humanoid one and a bird has no arms;
  parts that are the same keep the shared names. Same decision as the Ballista (T314).
- The first weights pulled the belly along with the thighs; fixed.
- Known: the wings cannot fold against the body; an edge between the thighs grows 8 cm in `fallen`,
  the limit of the check. The poses are tests, the clips are step 8.

## Review

Self-review by Claude on enlarged pictures; no independent reviewer ran.
