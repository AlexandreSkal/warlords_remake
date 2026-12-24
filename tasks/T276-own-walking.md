---
id: T276
title: Formations by kind of unit, and our own walking
status: review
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
waiting_on: owner
owner_action: Watch a group of mixed units move and a battle in the game; decide step 3b and the computer-match finding.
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

Done, 2026-12-24 (Claude, manual session).

**Rows by kind.** `Game/WarFormation.h/.cpp`: `RankOf` (flier: air; cavalry:
wing; spellcaster, siege, builder: rear; range above 0: shooter; else front)
and `Block`. `UWarMatch::Order` uses it; the block faces a move of 5 cells or
more in 8 directions and keeps its facing after a shorter one. Test
`Warlords.Game.Base.Formation`. Mechanics map `control/formations`: `partial`.

**Our own walking.** `URTSUnitMovement::Walk/Stop/IsWalking/Way`, used by
`UWarUnit::Walk` and `Halt` on a nav mesh, and by the order trail. Tests
`Warlords.RTSUnits.Walk` (bare world) and new checks in
`Warlords.Game.Buildings.Way` (nav mesh: own steps, engine asleep, speed seen
by others, height of the ground, two units on one spot part in their sleep).
`warlords.OwnWalking 0` gives walking back to the engine.

**Checks.** `unreal/scripts/build_and_test.sh`: tests passed (last full run
before the two timing columns `Apart` and `Moves` were added; after them the
build and the run of `time_battle.sh`). `node hub/server/schema/cli.js`: valid.

**Measured** (`time_battle.sh` with the new `LOOK_MARCH="0 4000"`, 1,600
units, about 1,500 walking; other sessions kept the machine about twice as
slow as in T271, so compare within this table only):

| | game thread ms | engine's part |
|---|---|---|
| March, engine's walking | 140 to 153 | CharacterMovement 62 to 65, TickActors 27 to 30 |
| March, ours, first version | 105 to 131 | three actor moves a unit a frame |
| March, ours, final | 66 to 80 | CharacterMovement 4 to 5, TickActors 5 |
| Fight, ours | 28 to 30 | |

Of the final 66 ms: our steps 3.3, the push 0.7, writing places to the actors
18.4, and `EndPhysics` + `EndOfFrameUpdates` + `SyncBodies` 16. A full march
of 1,600 is therefore about 30 frames a second on a quiet machine, not 60.
The fight was not measured against the engine's walking in the same hour.

**Not done, and why.**

- Step 3b (the actor follows a few times a second): out of scope here; the
  measurement now asks for it.
- One path for a group: each unit still asks; 1,600 asks in one step are a
  spike (`PathFind` column).
- Nobody watched a formation or a march on a screen.

**Finding for the owner: the computer-match test is fragile.**
`Warlords.Game.Computer.Match` failed with the rows at first. The cause is not
the rows: with small changes that should not matter (spacing 120/130/140 cm,
the order of units in a group) the same match ended at 2,270, 3,118, 3,358,
3,699, 3,941, 4,204, 5,043 and 5,093 s, and twice not within 5,400 s. In the
long ones both computers lose soldiers in defence around their mines and
never gather the next wave. With the final code it passes. The test was not
changed. This belongs to the computer player (T257/T275), not to this task.

## Review

No independent reviewer ran.
