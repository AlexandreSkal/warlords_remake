---
id: T228
title: Join the Dwarf Berserker and give him the shared skeleton
status: review
implementer: claude
reviewer: claude
branch: claude/T228-dwarf-berserker-rig
depends_on: [T227]
area: [art]
scope: [art/models/dwarves/dwarf-berserker/rig/**, content/art/dwarves/dwarf-berserker/**, tasks/T227-dwarf-berserker-3d.md, tasks/T228-dwarf-berserker-rig.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the joined and rigged Dwarf Berserker (model/assembled and rig/body, both VA01) in the Hub and go on to animation, or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-24): art step 7. Body, helmet and two
forearm blades in one mesh with one texture set, on the shared humanoid skeleton.

## Requirements

1. One mesh, one material, at most 6,000 triangles, 2048 px colour.
2. The shared skeleton (`art/pipeline/skeletons/humanoid.json`), no fingers.
3. Blades fixed to the forearms; the front cloth follows the legs.

## Acceptance checks

- [x] `verify.py` passes on the blend and on the exported FBX.
- [x] Bent in five poses (stand, blades raised, slash, crouch, stride) and looked
      at from the front, the side and the game camera.
- [x] `model/assembled` and `rig/body` in the Hub as review.
- [ ] Owner accepts them; then mark `blender`.

## Implementer report

- 5,844 triangles, 23 bones, one material, colour 2048 px, normal and ORM 1024 px.
  No Tripo credits.
- `verify.py` passes: limits, bones, axes, weights, rigid gear, holes, and in each
  pose stretch of the skin, blades against the body, legs against the front cloth
  and the floor.
- Known limits: with both blades high and the spikes outward the shoulder plates
  turn to the back; in a deep crouch the front cloth goes up with the knee.
- The poses are tests, the clips are step 8. Not in Unreal yet (step 9).

## Review

Self-review by Claude; no independent reviewer ran.
