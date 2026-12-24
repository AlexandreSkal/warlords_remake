---
id: T271
title: Units that stand still cost the engine nothing
status: in-progress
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
waiting_on:
owner_action:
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

## Review

No independent reviewer ran.
