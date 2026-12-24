---
id: T264
title: Cheap speed fixes of the rules, and the plan for 1,600 units at 60 frames
status: review
implementer: claude
reviewer: claude
branch: claude/T264-cheap-speed
depends_on: [T260]
area: [simulation, docs]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/**, unreal/WarlordsSpike/Config/**, unreal/WarlordsSpike/WarlordsSpike.uproject, unreal/scripts/time_battle*, unreal/scripts/ue/time_battle.py, unreal/NOTES.md, content/knowledge/unreal-engine-dossier.md, tasks/T264-cheap-speed.md, PROGRESS.md]
validation: [unit, manual]
critics: [critic-architecture]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on: owner
owner_action: Read "Reaching 1,600 units at 60 frames a second" in the dossier and say which next steps to start.
---

## Goal

Owner, 2026-12-24, after reading the dossier (T260): do the cheap fixes first.
Then analyse what "each unit is a full engine character" means and what can be
done about it. The game has maps of eight players; at about 200 units each
that is 1,600 units, and the owner wants at least 60 frames a second there,
not 30. Give a second list of next steps when done.

## Context

- Dossier: `content/knowledge/unreal-engine-dossier.md`, findings F3, F4, F5,
  F6, F10, F16 are the cheap ones; F1 is the engine character.
- T257 (computer player) is in work in another session and changes a few
  lines of `WarBuildings.cpp`, `WarUnit.cpp`, `WarGameMode.*`, `WarTypes.h`.
  Keep changes in those files small. T263 works on the trees.

## Scope

- Measure first: a column of the CSV profiler for each of our systems, so the
  fixes go where the time is.
- The cheap fixes, with no change of behaviour: all tests stay green.
- The analysis and the plan in the dossier.

## Out of scope

- Replacing the engine's movement component (the plan describes it; it is the
  next task).
- Network, packaged build, quality levels.

## Acceptance

- `unreal/scripts/build_and_test.sh` passes.
- `time_battle.sh` before and after, same machine state, in the report.
- The dossier says how 1,600 units reach 60 frames a second, in steps, with
  what each step is expected to give and how that was estimated.

## Implementer report

Changed: the rules in `Game/` (`WarCombat.*`, `WarUnit.*`, `WarBuilding.*`,
`WarRules.cpp`, `WarCatalog.h`, `WarStandIn.cpp`, `WarMatch.*`), new
`Game/WarTiming.*`, one `WAR_TIME` line in each system, a test `Base.Seed`,
`Config/DefaultEngine.ini`, `unreal/scripts/time_battle*`, the dossier,
`unreal/NOTES.md`, `PROGRESS.md`.

What was done:

- A CSV column for each of our systems. It showed combat is nearly all of our
  rules, and choosing a target three quarters of combat.
- Cheap fixes: names made once; target-choice numbers in fields; sheet, arms
  and clips kept after the first lookup; the grid keeps place, size and side
  of each body, so a look drops friends and far bodies without asking them;
  the class of a unit type kept after its first spawn; `-WarSeed=N` and the
  seed in the log; the Android file server section with its token removed.
- Not done on purpose: lists by kind (F5), measured at 0.2 ms of 27; the
  unused plugins, because other sessions were building maps.
- One known difference: within one step, a search sees a unit where it stood
  when the step began. A unit that leaves a building in the middle of a step
  is found at its door one step (0.05 s) later. All tests pass with it.

Checks:

- `unreal/scripts/build_and_test.sh`: tests passed, also after merging main
  (T235, T265, T266; one conflict in `WarCombat.cpp`, resolved).
- Combat step, `Warlords.Game.Combat.Crowd`, 400 units, three runs each,
  taken in turns on a busy machine: before 8.18, 8.89, 5.94 ms a step; after
  3.05, 2.68, 2.27.
- `time_battle.sh`, 1,600 units fighting. Before, quiet machine: game thread
  27.4 ms; Combat 4.25, CharacterMovement 11.83. After, machine busy and about
  twice as slow: Combat 3.63, CharacterMovement 25.48, Look 0.70 (it was 3.77
  against CharacterMovement 15.66 before the grid change). Compared with the
  movement component of the same run, combat costs 2.5 times less.
- The `still` part: game thread 66.8 to 22.9 ms with 1,600 units, 36.3 to
  13.8 with 800 (busy machine).
- No before-and-after frame times on a quiet machine: other sessions used the
  processor and the graphics card the whole time.

Incident: at 16:58 and 16:59 the graphics driver reset twice while five
Unreal programs ran at once (three of the T263 session, one of T257, one of
this task). Two of my runs ended with a lost device. I cannot tell which
program triggered it. After that I ran the graphics measurement only when no
other editor was open.

## Review

No independent reviewer ran.
