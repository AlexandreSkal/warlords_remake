---
id: T271
title: Units that stand still cost the engine nothing
status: review
implementer: claude
reviewer: claude
branch: claude/T271-sleeping-units
depends_on: [T264]
area: [simulation]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/RTSUnitMovement*, unreal/scripts/time_battle*, unreal/scripts/ue/time_battle.py, unreal/NOTES.md, content/knowledge/unreal-engine-dossier.md, tasks/T271-sleeping-units.md, PROGRESS.md]
validation: [unit, manual]
critics: [critic-architecture]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on: owner
owner_action: Watch a battle in the game and say whether units behave as before; then say whether to start our own walking with formations.
---

## Goal

Owner, 2026-12-24: start with step 1 of the dossier ("Reaching 1,600 units at
60 frames a second"): a unit that stands still sleeps. The engine visits every
unit four times a frame (the unit, its movement component, its controller, the
path follower) even when it has stood for a minute, and in a battle seven of
eight units stand. The goal is 1,600 units at 60 frames a second.

## Context

- `URTSUnitMovement` already has the list of units and pushes them apart.
- T264 measured the floor with every engine tick off: a third of the frame.
- The owner also asked about formations by kind of unit (archers behind). That
  belongs to step 3, our own walking; noted in the dossier, not done here.

## Scope

- A unit that has stood for half a second gets no engine tick. It wakes when
  it is asked to walk, pushed by a neighbour, moved from outside or changes
  its way of moving. `warlords.SleepingUnits 0` switches it off.
- `time_battle.sh` shows how many units sleep.

## Out of scope

Our own walking, formations, anything in `Game/`.

## Acceptance

- A test shows a unit falling asleep and each way of waking.
- `unreal/scripts/build_and_test.sh` passes.
- `time_battle.sh` with the switch on and off, in the same session.

## Implementer report

Changed: `RTSUnitMovement.h/.cpp` (sleep and wake, the switch, two CSV
numbers), `RTSUnitMovementTest.cpp` (new test `Warlords.RTSUnits.Sleep`),
`time_battle_table.py` (asleep n of m), the dossier (step 2 done, formations
noted under step 3), `unreal/NOTES.md`, `PROGRESS.md`.

Checks:

- `unreal/scripts/build_and_test.sh`: tests passed. The new test covers:
  falls asleep after standing, no part ticks then, wakes when asked to walk,
  when moved from outside, when pushed, when it dies; the switch; leaving the
  army gives its ticks back.
- `time_battle.sh` with 1,600 units, three runs in a row, one other editor
  open, the processor getting busier from run to run (load 27 to 39):

  | Run | Game thread, fight | Engine for units (movement, ticks, queue) | Combat (ours, unchanged) |
  |---|---|---|---|
  | on | 14.2 ms | 4.7 | 1.77 |
  | off | 100.2 | 63.0 | 5.62 |
  | on again | 54.6 | 15.1 | 6.11 |

  Combat is the same code in all three, so it shows how slow the machine was.
  Engine cost for units divided by combat: 11.2 off, 2.7 and 2.5 on. Frame in
  the first run: 14.7 ms mean, 20.2 for the worst 5%. 1,486 of 1,702 slept.
- The fights ended alike: 1,555, 1,550 and 1,553 units left of 1,600.
- Not checked: nobody watched a battle on a screen. No run on a free machine.
- The first four seconds after the armies appear took 33 to 40 ms a frame in
  the first run; not looked into.

## Review

No independent reviewer ran.
