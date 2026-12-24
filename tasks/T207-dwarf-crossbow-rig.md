---
id: T207
title: Join the Dwarf Crossbow and give it the shared skeleton
status: review
implementer: claude
reviewer: claude
branch: claude/T207-dwarf-crossbow-rig
depends_on: [T203]
area: [art]
scope: [art/models/dwarves/dwarf-crossbow/rig/**, content/art/dwarves/dwarf-crossbow/**, tasks/T203-dwarf-crossbow-3d.md, tasks/T207-dwarf-crossbow-rig.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/assembled and rig/body (VB01) in the Hub; start the animation or ask for a new version
---

## Goal

Owner request from the Hub Flow (2026-12-24): art step 7. Body, hat, quiver and
crossbow in one mesh with one texture set, on the shared humanoid skeleton.

## Requirements

1. One mesh, one material, at most 6,000 triangles, 2048 px colour.
2. The shared skeleton (`art/pipeline/skeletons/humanoid.json`), no fingers.
3. The crossbow is held by the stock in the right hand and can be aimed with the
   left hand under it, without the hands or the stock going through the body.

## Acceptance checks

- [x] `verify.py` passes on the blend and on the exported FBX.
- [x] Bent in carry, aim, reload and stride poses and looked at from the game camera.
- [x] `model/assembled` and `rig/body` in the Hub as review.

## Implementer report

- 5,978 triangles, 23 bones, one material, colour 2048 px, normal and ORM 1024 px.
  No Tripo credits.
- `verify.py` passes on blend and FBX: limits, bones, axes, weights, rigid gear,
  no holes, and five poses (carry, ready, aim, reload, stride) with stretch of the
  skin, crossbow against the body, hat against quiver, floor and reach of the hands.
- Changed against the light set: stock slimmer in the hand, trigger closer to the
  wood, quiver further out and lower so that the hat brim clears it.
- Known limits: the string has no bone; the wrists bend up to 85 degrees in the
  reload test. The poses are tests, the clips are step 8.
- Not in Unreal yet (step 9). Step `blender` is left for the owner's approval.

## Review

Self-review by Claude; no independent reviewer ran.
