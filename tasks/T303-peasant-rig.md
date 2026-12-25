---
id: T303
title: Join the Human Peasant and give him the shared skeleton
status: review
implementer: claude
reviewer: claude
branch: claude/T303-peasant-rig
depends_on: [T297]
area: [art]
scope: [art/models/humans/peasant/rig/**, art/pipeline/tools/join_unit.py, art/pipeline/README.md, content/art/humans/peasant/**, tasks/T297-peasant-3d.md, tasks/T303-peasant-rig.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/assembled and rig/body (VA01) in the Hub; start the animation or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-24): art step 7. Body and pick hammer in
one mesh with one texture set, on the shared humanoid skeleton.

## Acceptance checks

- [x] One mesh, one material, at most 6,000 triangles, 2048 px colour.
- [x] The shared skeleton, no fingers; the hammer closed in the right hand.
- [x] `verify.py` passes on the blend and on the exported FBX.
- [x] Bent in five poses and looked at from the game camera.
- [x] `model/assembled` and `rig/body` in the Hub as review.
- [ ] Owner accepts them; then mark `blender`.

## Implementer report

- 5,992 triangles, 23 bones, one material. No Tripo credits.
- The extra finger of each hand is gone and the right thumb is longer.
- `join_unit.py`: new `charts()` for large texture pieces, used only when a unit asks
  for it, and `lowest` in `drop_hidden()`. The same repair of folded faces in the
  light body (T297) selected the whole mesh and cut its texture in 2,179 pieces;
  the light model stays as it is, the joined one has 148.
- The check for legs through the tunic first counted a raised thigh in front of the
  hem (10% when kneeling). It now counts only trousers that the tunic covers at
  rest; the limit stayed at 5%, the highest is 0.3%.
- Known: the pointed fingertips show very close up. The poses are tests, the clips
  are step 8. Not in Unreal yet (step 9).

## Review

Self-review by Claude; no independent reviewer ran.
