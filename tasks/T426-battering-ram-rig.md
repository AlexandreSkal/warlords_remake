---
id: T426
title: Join the Battering Ram and give it a skeleton of its own
status: review
implementer: claude
reviewer: claude
branch: claude/T426-battering-ram-rig
depends_on: [T404]
area: [art]
scope: [art/models/dwarves/asba/rig/**, content/art/dwarves/asba/**, art/pipeline/README.md, tasks/T404-battering-ram-3d.md, tasks/T426-battering-ram-rig.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve the joined model and the skeleton of the Battering Ram in the Hub, or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-25): art step 7. The light parts in one mesh
with one texture set, with bones.

## Acceptance checks

- [x] One mesh, one material, at most 6,000 triangles, 2048 px colour.
- [x] `root` on top, at most 35 bones; wheels, slings, log, head, frames and pole can move.
- [x] Every part where the accepted light model has it.
- [x] `verify.py` passes on the blend and on the exported FBX; the swing cuts nothing.
- [x] Five poses looked at from the game camera.
- [x] `model/assembled` and `rig/body` in the Hub as review.
- [ ] Owner accepts them; then mark `blender`.

## Implementer report

- 5,983 triangles, one material, 18 bones. No Tripo credits. `verify.py` passes.
- Change from the request: not the shared skeleton. It is a humanoid one and a machine has no
  body to put it in, as with the Ballista (T314). `root` is still the top bone and the armature is named `Armature`.
- The check found the loose rope ends going through the cross beams; they got bones of their own.
- The poses are tests, the clips are step 8. The stub axles stay on the frame when a wheel comes off.
- How to swing the log and the limits: `art/models/dwarves/asba/rig/README.md`.

## Review

Self-review by Claude; no independent reviewer ran.
