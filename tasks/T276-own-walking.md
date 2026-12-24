---
id: T276
title: Formations by kind of unit, and our own walking
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T276-own-walking
depends_on: [T271]
area: [simulation, gameplay]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/**, unreal/scripts/time_battle*, unreal/scripts/ue/time_battle.py, unreal/NOTES.md, content/mechanics-map/control.json, content/knowledge/unreal-engine-dossier.md, tasks/T276-own-walking.md, PROGRESS.md]
validation: [unit, manual]
critics: [critic-architecture, critic-gameplay]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-24: start our own walking with formations (step 3 of
"Reaching 1,600 units at 60 frames a second" in the dossier). The goal is
1,600 units at 60 frames a second also when a whole army marches, and the
formation of WBC2 and Age of Empires: a group sent to a place stands in order,
archers behind.

## Context

- `content/mechanics-map/control.json`, card `formations`: decided "same as
  WBC2": Block by default, shooters at the back, the strongest in front, the
  shape faces the way of a move of 5 cells or more, in 8 directions.
- T271: a unit at rest gets no engine tick. A walking one still costs the
  engine's movement component, controller and path follower.
- Other sessions work in `Game/` (hero, computer player): keep changes there
  small.

## Scope

Two parts, each merged when it is green:

1. **Rows by kind.** A group sent to a place forms a Block: fighters by hand
   in front, strongest first; shooters behind; spellcasters, siege and
   builders last; riders on the two wings; fliers in a block of their own.
   Kinds come from `tags` and range of the unit sheets.
2. **Our own walking.** `URTSUnitMovement` walks a unit along its path by
   itself; the engine's movement component, controller and path follower stay
   asleep. A console variable puts the engine's way back.

## Out of scope

- The other seven shapes, turning a formation by hand, the formation key.
- One path for a whole group, flow fields.
- Places in our own arrays with the actor following later (dossier, step 3,
  second half): only if the measurement asks for it.

## Acceptance

- Tests for the rows, the facing and the walking; `build_and_test.sh` passes.
- `time_battle.sh` with a march of all units, our walking on and off.

## Implementer report

## Review

No independent reviewer ran.
