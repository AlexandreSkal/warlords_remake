---
id: T333
title: A walking unit's actor follows its place a few times a second
status: in-progress
implementer: claude
reviewer: codex
branch: claude/T333-actor-follows
depends_on: [T276]
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/**, unreal/scripts/**, unreal/NOTES.md, content/knowledge/unreal-engine-dossier.md, PROGRESS.md, tasks/T333-actor-follows.md]
validation: [unit, manual]
critics: [critic-architecture]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Step 3b of "Reaching 1,600 units at 60 frames a second" in
`content/knowledge/unreal-engine-dossier.md` (owner, 2026-12-25: "pode começar
o passo 3b"). A unit that walks by our own steps keeps its true place in
`URTSUnitMovement`; the picture and the rules read it there, and the Unreal
actor is put there only a few times a second. In T276, with 1,600 units on the
march, our steps cost 3.3 ms a frame and writing the place to the actor in
every frame, with the engine's work that follows from it, about 34 of 66 ms.

## Context

- `URTSUnitMovement::Step` and `Tick` write each walking unit's actor once a
  frame (`SetActorLocationAndRotation`).
- The rules read a unit's place through `UWarBody::Place()`; selection is done
  on the screen from `Place()`, not by a trace against the capsule.
- `URTSUnitRenderer::Move` draws from the transform of the unit's own hidden
  mesh; `URTSSelectionRings::Show` reads the actor.
- Measure with `unreal/scripts/time_battle.sh <out> 800` and
  `LOOK_MARCH="dx dy"`; the machine is usually busy, compare within one run.

## Scope

The movement, the renderer, the rings, `UWarBody`/`UWarUnit` and their tests;
the timing scripts; the notes and the dossier.

## Requirements

1. While a unit walks by our steps its true place and facing live in
   `URTSUnitMovement`; its actor is put there at most every
   `warlords.ActorEvery` seconds (0 = every frame, as before), not all units
   in the same frame, and at once when it stops.
2. `UWarBody::Place()`, the picture of the unit, its selection ring and the
   spacing between units use the true place in every frame.
3. A unit moved from outside (`SetActorLocation` and the like) is at that
   place at once, for every reader, and walks on from there.
4. A unit that draws itself with its own mesh (`warlords.GpuUnits 0`, or no
   batch) still has its actor moved in every frame.
5. Measured against `warlords.ActorEvery 0` in the same run.

## Acceptance checks

- [ ] `Warlords.RTSUnits.Walk` fails before the change and passes after it:
      the true place moves in every frame, the actor only a few times a second.
- [ ] `unreal/scripts/build_and_test.sh` passes.
- [ ] A march of 1,600 measured with and without the change.

## Implementer report

(pending)

## Review

(pending)
