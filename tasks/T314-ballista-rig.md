---
id: T314
title: Join the Ballista and give it a skeleton of its own
status: review
implementer: claude
reviewer: claude
branch: claude/T314-ballista-rig
depends_on: [T311]
area: [art]
scope: [art/models/dwarves/ballista/rig/**, content/art/dwarves/ballista/**, art/pipeline/README.md, tasks/T311-ballista-3d.md, tasks/T314-ballista-rig.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/assembled and rig/body (VA01) in the Hub; start the animation or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-24): art step 7. The six light parts in one
mesh with one texture set, with bones.

## Acceptance checks

- [x] One mesh, one material, at most 6,000 triangles, 2048 px colour.
- [x] `root` on top, at most 35 bones; wheels, winch, stock, bow, string and bolt can move.
- [x] Every part where the accepted light model has it.
- [x] `verify.py` passes on the blend and on the exported FBX.
- [x] Six poses looked at from the game camera.
- [x] `model/assembled` and `rig/body` in the Hub as review.
- [ ] Owner accepts them; then mark `blender`.

## Implementer report

- 5,903 triangles, one material, 16 bones. No Tripo credits. `verify.py` passes.
- Change from the request: not the shared skeleton. It is a humanoid one and a machine has no
  body to put it in. `root` is still the top bone and the armature is named `Armature`.
- The check found the carriage 21 cm in the floor in the first `wreck` pose; fixed.
- Known: the string gets up to 24 cm shorter a side between loaded and shot; 8,414 points, more
  than a dwarf. The poses are tests, the clips are step 8.
- For step 9: three Unreal scripts look for foot and pelvis bones (README of the folder).

## Review

Self-review by Claude; no independent reviewer ran.
