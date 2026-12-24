---
id: T213
title: Join the Dwarven Smith and give him the shared skeleton
status: review
implementer: claude
reviewer: claude
branch: claude/T213-dwarven-smith-rig
depends_on: [T206]
area: [art]
scope: [art/models/dwarves/dwarven-smith/rig/**, content/art/dwarves/dwarven-smith/**, tasks/T206-dwarven-smith-3d.md, tasks/T213-dwarven-smith-rig.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/assembled and rig/body (VA01) in the Hub; start the animation or ask for a new version
---

## Goal

Owner request from the Hub Flow (2026-12-24): art step 7. Body, cap, tongs and
two hammers in one mesh with one texture set, on the shared humanoid skeleton.

## Requirements

1. One mesh, one material, at most 6,000 triangles, 2048 px colour.
2. The shared skeleton (`art/pipeline/skeletons/humanoid.json`), no fingers.
3. A hammer closed in each hand; the long apron follows the legs and they do not
   come through it in a walk.

## Acceptance checks

- [x] `verify.py` passes on the blend and on the exported FBX.
- [x] Bent in five poses (stand, raised hammer, strike, work on one knee, stride)
      and looked at from the game camera.
- [x] `model/assembled` and `rig/body` in the Hub as review.

## Implementer report

- 5,973 triangles, 23 bones, one material, colour 2048 px, normal and ORM 1024 px.
  No Tripo credits.
- `verify.py` passes: limits, bones, axes, weights, rigid gear, holes, and in each
  pose stretch of the skin, gear against the body, legs against the apron, floor
  and reach of the hands.
- Changed against the light set: the sixth finger Tripo gave each hand is gone,
  the haft is a little slimmer in the hand, and the smallest folds of trousers and
  boots are merged to pay for the closed hands.
- The test for gear inside the body first used the side of the nearest face and
  failed one pose falsely (a hammer in front of him, "40 cm inside"). It now counts
  crossings along five rays.
- Known limits: the tongs are rigid and stand a little off the trousers when he
  bends; three small slits of the light model remain, behind cloth.
- The poses are tests, the clips are step 8. Not in Unreal yet (step 9). Step
  `blender` is left for the owner's approval.

## Review

Self-review by Claude; no independent reviewer ran.
