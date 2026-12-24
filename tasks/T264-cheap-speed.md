---
id: T264
title: Cheap speed fixes of the rules, and the plan for 1,600 units at 60 frames
status: in-progress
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
waiting_on:
owner_action:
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

## Review

No independent reviewer ran.
