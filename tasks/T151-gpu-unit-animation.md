---
id: T151
title: Animate units on the GPU
status: in-progress
implementer: claude
reviewer: codex
branch: claude/T151-gpu-unit-animation
depends_on: [T146]
area: [gameplay, art]
scope: [unreal/**, tasks/T151-gpu-unit-animation.md, art/pipeline/README.md]
validation: [unit, manual]
critics: [critic-architecture]
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Test L_TerrainLook, then close the editor so builds and timings can run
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
3. Dwarf gear follows the body: merge body and gear into one mesh.
4. Units keep the front light of T146 (lighting channel 1) and selection.
5. A switch puts the old path back, for comparison and for heroes.

## Acceptance checks

- [ ] Tests for the state choice and for instances added, moved and removed
      with their units fail before and pass after.
- [ ] 300 units: frame time with the old and the new path, same scene, no
      other editor running.
- [ ] Pictures near and far, old and new path.
- [ ] `check_move.py` still passes.
- [ ] The owner looks at it in Play.
