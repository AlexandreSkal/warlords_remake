---
id: T212
title: Join the Dwarf Lord and give him the shared skeleton
status: review
implementer: claude
reviewer: claude
branch: claude/T212-dwarf-lord-rig
depends_on: [T210]
area: [art]
scope: [art/models/dwarves/dwarf-lord/rig/**, art/pipeline/tools/join_unit.py, art/pipeline/README.md, content/art/dwarves/dwarf-lord/**, tasks/T210-dwarf-lord-3d.md, tasks/T212-dwarf-lord-rig.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/assembled and rig/body (VA01) in the Hub; start the animation or ask for a new version
---

## Goal

Owner request from the Hub Flow (2026-12-24): art step 7. Body, helm and poleaxe
in one mesh with one texture set, on the shared humanoid skeleton.

## Requirements

1. One mesh, one material, at most 6,000 triangles, 2048 px colour.
2. The shared skeleton (`art/pipeline/skeletons/humanoid.json`), no fingers.
3. The poleaxe is held in the right hand and can be used with both, without the
   haft going through the body. The mane does not cut the back plate.

## Acceptance checks

- [x] `verify.py` passes on the blend and on the exported FBX.
- [x] Bent in guard, carry, raised, strike and stride poses and looked at from the game camera.
- [x] `model/assembled` and `rig/body` in the Hub as review.

## Implementer report

- 5,991 triangles, 23 bones, one material, colour 2048 px, normal and ORM 1024 px.
  No Tripo credits.
- `verify.py` passes on blend and FBX: limits, bones, axes, weights, rigid gear, no
  holes, and in five poses stretch of the skin, poleaxe against the body along the
  whole haft, mane against the back, floor and reach of the hands.
- Changed against the light set: haft 5.3 cm across instead of 7, both hands
  closed, nose guard leaning on the dome.
- Known limits: the upper shoulder plate touches the cheek plate when a shoulder
  comes far forward; the blow must be a sweep because of the belly. The poses are
  tests, the clips are step 8.
- Not in Unreal yet (step 9). Step `blender` is left for the owner's approval.

## Review

Self-review by Claude; no independent reviewer ran.
