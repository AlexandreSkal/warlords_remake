---
id: T502
title: Join the Catapult and give it a skeleton of its own
status: review
implementer: claude
reviewer: claude
branch: claude/T502-catapult-rig
depends_on: [T501]
area: [art]
scope: [art/models/dwarves/asca/rig/**, content/art/dwarves/asca/**, art/pipeline/README.md, tasks/T501-catapult-3d.md, tasks/T502-catapult-rig.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve model/assembled and rig/body of the Catapult in the Hub, or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-27): art step 7. The light parts in one mesh
with one texture set, with bones.

## Acceptance checks

- [x] One mesh, one material, at most 6,000 triangles, 2048 px colour.
- [x] `root` on top, at most 35 bones; wheels, arm, counterweight, sling, ball, winch, levers and towers can move.
- [x] Every part where the accepted light model has it.
- [x] `verify.py` passes on the blend and on the exported FBX; the whole shot cuts nothing.
- [x] Seven poses looked at from the game camera.
- [x] `model/assembled` and `rig/body` in the Hub as review.
- [ ] Owner accepts them; then mark `blender`.

## Implementer report

- 5,956 triangles, one material, 16 bones. No Tripo credits. `verify.py` passes.
- Change from the request: not the shared skeleton. It is a humanoid one and a machine has no body to put it in,
  as with the Ballista (T314) and the Battering Ram (T426). `root` is still the top bone, the armature is `Armature`.
- The check found that a counterweight that hangs straight down cuts the cross beams in the middle of the shot.
  It swings to the rear with the arm, as in WBC2; the limits are in `art/models/dwarves/asca/rig/README.md`.
- The poses are tests, the clips are step 8. Not seen in Unreal.
- Still open from T486: blue only on the two caps, or also a blue winding on the arm (VB01). It changes the texture,
  so it is cheapest to decide before the animation.

## Review

Self-review by Claude, by eye and with `verify.py`; no independent reviewer ran.
