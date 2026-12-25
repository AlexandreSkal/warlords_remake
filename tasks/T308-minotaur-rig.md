---
id: T308
title: Join the Minotaur and give him the shared skeleton and a chain that swings
status: review
implementer: claude
reviewer: claude
branch: claude/T308-minotaur-rig
depends_on: [T304]
area: [art]
scope: [art/models/minotaurs/minotaur/rig/**, content/art/minotaurs/minotaur/**, tasks/T304-minotaur-3d.md, tasks/T308-minotaur-rig.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/assembled and rig/body (VA01) in the Hub; start the animation or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-24): art step 7. Body and flail in one
mesh with one texture set, on the shared humanoid skeleton.

## Acceptance checks

- [x] One mesh, one material, at most 6,000 triangles, 2048 px colour.
- [x] The shared skeleton, no fingers; the grip closed in the right hand; the chain bends.
- [x] `verify.py` passes on the blend and on the exported FBX.
- [x] Bent in five poses and looked at from the game camera.
- [x] `model/assembled` and `rig/body` in the Hub as review.
- [ ] Owner accepts them; then mark `blender`.

## Implementer report

- 5,996 triangles, one material, 30 bones: the 23 shared ones and 7 for the flail
  (grip, five links, ball), limit 35. No Tripo credits. `verify.py` passes.
- The grip is 6 cm across inside the fist instead of 10; 214 triangles on flat
  places of the body paid for the hands.
- First bakes smeared the mane and the back of the coat although `verify.py` passed;
  found by eye against the light model. Cause: `charts()` with its default bend. Fixed
  here with `bend=.7`, and the check now measures it. The Peasant does not have it.
- Known: the thumb lies beside the grip and does not go round it, seen only from
  below; the raised arm bends the wrist by 78 degrees. The poses are tests, the clips are step 8.
- For step 8: a hanging arm puts the ball in the floor; keep the hand at 1.0 m or higher.
- Not in Unreal yet (step 9); the extra bones have not been imported there.

## Review

Self-review by Claude; no independent reviewer ran.
