---
id: T333
title: A walking unit's actor follows its place a few times a second
status: review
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
waiting_on: owner
owner_action: Move a group across the map in a match and watch that it walks smoothly; say whether to go on with dossier steps 4 and 5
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

- [x] `Warlords.RTSUnits.Walk` fails before the change and passes after it:
      the true place moves in every frame, the actor only a few times a second.
- [x] `unreal/scripts/build_and_test.sh` passes.
- [x] A march of 1,600 measured with and without the change.

## Implementer report

Changed: `RTSUnitMovement.h/.cpp` (`FRTSUnitPlace`, `Where`, `Facing`,
`PlaceOf`, `Ahead`, `ShowsItself`, `Adopt`, `Settle`, `warlords.ActorEvery`),
`RTSUnitRenderer.h/.cpp` (draws from the true place, tells the movement which
units draw themselves), `RTSSelectionRings.cpp`, `Game/WarBody.h/.cpp`
(`Place()` reads the true place, new `Facing()`), `Game/WarUnit.cpp`,
`Game/WarMatch.cpp`, `Game/Combat/WarCombat.cpp`, the two tests,
`unreal/NOTES.md`, the dossier, `PROGRESS.md`.

Checks:

- `Warlords.RTSUnits.Walk`, with the new checks and an empty interface, failed:
  "its actor follows a few times a second: 30" and "never far behind: 0 cm".
  After the change it passes.
- `Warlords.RTSUnits.Renderer` has a new check (a walking unit is drawn where
  it is in every one of 20 frames while its actor is behind). It was written
  after the change and was not seen failing.
- `unreal/scripts/build_and_test.sh`: "tests passed", exit 0.

Measured 2026-12-25 with `LOOK_MARCH="0 4000" time_battle.sh <out> 800`, 1,600
units, about 1,500 walking, load 16 to 42 from other sessions, ms a frame:

| run | `warlords.ActorEvery` | game thread, march | `Moves` | `EndPhysics` | `EndOfFrameUpdates` | game thread, standing |
|---|---|---|---|---|---|---|
| c0 | 0 (every frame) | 80.3 | 20.3 | 11.2 | 6.7 | 133.0 |
| c25 | 0.25 | 33.5 | 4.6 | 3.1 | 1.7 | 29.0 |
| d0 | 0 | 43.8 | 11.9 | 4.7 | 3.8 | 38.9 |
| d25 | 0.25 | 34.4 | 4.4 | 3.2 | 1.6 | 34.3 |

Run c0 had the highest load, so the pair d0/d25 is the fairer one: 43.8 to
34.4 ms. With the change a march costs what the same army costs standing.

A first set of four runs with `LOOK_MARCH="0 30000"` is not counted: that
place is off the map and almost nobody walked.

Not done, not checked:

- Not measured on a quiet machine, so there is no frames-a-second number for
  the goal of 60.
- Nobody watched a march on a screen.
- A network client would see the actor's place four times a second.
- Standing units that are pushed in a fight still move their actor at once.
- `/tmp` on pc-gamer (tmpfs, 16 GB) filled up during the task with scratch
  files of other sessions; only this session's own 58 MB were deleted.

No independent reviewer ran.

## Review

(pending)
