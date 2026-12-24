---
id: T214
title: Join the RuneLord and give him the shared skeleton
status: review
implementer: claude
reviewer: claude
branch: claude/T214-runelord-rig
depends_on: [T211]
area: [art]
scope: [art/models/dwarves/runelord/rig/**, content/art/dwarves/runelord/**, tasks/T211-runelord-3d.md, tasks/T214-runelord-rig.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/assembled and rig/body (VA01) of the RuneLord in the Hub; start the animation or ask for a new version
---

## Goal

Owner request from the Hub Flow (2026-12-24): art step 7. Body and staff in one
mesh with one texture set, on the shared humanoid skeleton.

## Requirements

1. One mesh, one material, at most 6,000 triangles, 2048 px colour.
2. The shared skeleton (`art/pipeline/skeletons/humanoid.json`), no fingers.
3. The staff is held in the right hand and can be taken with both, without going
   through the body, the mail or the sash.

## Acceptance checks

- [x] `verify.py` passes on the blend and on the exported FBX.
- [x] Bent in six poses and looked at from the game camera.
- [x] `model/assembled` and `rig/body` in the Hub as review.
- [ ] Owner accepts them; then mark `blender`.

## Implementer report

- 5,953 triangles, 23 bones, one material, colour 2048 px, normal and ORM 1024 px.
  No Tripo credits.
- `verify.py` checks limits, bones, axes, weights, rigid staff, holes, and in six
  poses (stand, walk, point, raise, strike, knee) the stretch of the skin, staff
  against trunk, head and legs, floor and reach of the hands.
- Changed against the light set: thinner shaft, so that the hand can close.
- Known limits: seen up close the finger tips are angular; the wrist bends 72
  degrees when he stands with the staff on the floor; the runes do not glow yet.
- Not in Unreal yet (step 9). Step `blender` is left for the owner's approval.

## Review

Self-review by Claude; no independent reviewer ran.
