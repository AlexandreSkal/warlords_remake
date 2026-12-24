---
id: T151
title: Animate units on the GPU
status: review
implementer: claude
reviewer: codex
branch: claude/T151-gpu-unit-animation
depends_on: [T146, T156]
area: [gameplay, art]
scope: [unreal/**, tasks/T151-gpu-unit-animation.md, art/pipeline/README.md]
validation: [unit, manual]
critics: [critic-architecture]
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Play L_TerrainLook; walk and fight with the units; warlords.GpuUnits 0 or 1 in the console compares.
---

## Goal

Hundreds of units on screen without the CPU posing each skeleton. Owner,
2026-12-23: "pode começar pela animação na placa de vídeo".

## Context

Measured in T146, 300 idle units at 1080p: 30.3 ms posing every frame,
20.3 ms posing every third frame (current), 12.1 ms with no animation. The
frame is CPU bound; controllers and movement cost only about 1 ms.

What a unit is today:

| | Meshes | Vertices (nearest) | Bones | LODs |
|---|---|---|---|---|
| Dwarf | 4 (body, helmet, axe, shield) | 35.6k | 88 | 1 |
| Skeleton | 1 | 72.3k | 87 | 4 |

UE 5.9 already has the parts (read in the engine source, not run yet):

- `UInstancedSkinnedMeshComponent`: many copies of one skeletal mesh in one
  component, with Nanite or normal meshes and LOD choice on the GPU.
- `UAnimSequenceTransformProviderData`: samples the clips on the GPU. Each
  instance has its own track: clip, position, play rate, blend time, and
  blend spaces (`SetAutoPlayData`, `SetBlendSpaceData`).
- `UAnimBank`: simpler and baked; each bank entry has one shared position.
  Fallback, as is the `AnimToTexture` plugin.

## Requirements

1. One manager owns an instanced component per unit mesh. A unit keeps its
   pawn (movement, selection, orders); its own skeletal meshes are hidden and
   do not tick.
2. Idle, walk and attack, chosen from what the unit does, cross-faded, and
   started at different times so an army does not move in step.
3. Dwarf gear follows the body.
4. Units keep the front light of T146 (lighting channel 1) and selection.
5. A switch puts the old path back, for comparison and for heroes.

## Result

- `RTSUnitClips`, a component on a unit's Blueprint: idle clip, moving clip
  and its ground speed. A unit without it (a hero) keeps its own skeleton.
- `RTSUnitRenderer`, a world subsystem: one `UInstancedSkinnedMeshComponent`
  per mesh; each unit has a track in it. The unit's own meshes are hidden, do
  not tick and have no collision.
- Gear is not merged: helmet, axe and shield are batches of their own that
  play the same clip at the same time, so gear tiers can still be swapped.
- `ue/gpu_units.py` prepares meshes, materials and Blueprints, and measures
  the ground speed from the feet. New models: add them to its list.

## Acceptance checks

- [x] `Warlords.RTSUnits.Choice` and `.Renderer` failed on a stub, pass now;
      all 5 tests pass.
- [x] 300 units at 1080p, same run, no other editor:

      | | CPU | GPU |
      |---|---|---|
      | standing | 32.7 ms | 11.9 ms |
      | 290 of 300 walking | 70.2 ms | 23.2 ms |

      Of the walking gain, 26 ms (49.4 to 23.2) came from dropping the
      physics bodies of the hidden meshes.
- [x] Pictures near and far, both paths; attack, with gear, and back to idle.
- [x] `check_move.py` 4 of 4; a click finds 40 of 40 units both ways; shadows
      steady (largest jump 0.08 points, CPU 0.09).
- [ ] The owner looks at it in Play.

## Known limits

- What is left of the walking cost was not profiled again; before the physics
  fix `CharacterMovementComponent` was the largest item. Simpler movement for
  common units would be the next step.
- The same action played twice in a row without idle between is not restarted.
- A material changed on one unit is not shown (team colour will need per
  instance data).
