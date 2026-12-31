---
id: T719
title: Fliers a little higher
status: review
implementer: claude       # the owner asked in chat, 2026-12-31
reviewer: codex
branch: claude/T719-higher-fliers
depends_on: [T718]
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/**, unreal/units/*.json, unreal/scripts/ue/gpu_units.py, unreal/NOTES.md, tasks/T719-*, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on: owner
owner_action: look at Griffons, Eagles, Harpies and bats in "Army against army"; say if higher or lower
---

## Goal

Owner, 2026-12-31 (chat): flying units a little higher, for a stronger feeling of flight. Only a little.

## Acceptance checks

- [x] The five fliers of the game hang higher: Griffon and Eagle 70 cm, Harpy, Giant Bat and Firebat 60 cm.
- [x] Their blows still reach a Dwarf, and the dead lie on the ground.
- [x] Clicks, arrows and the life bar follow: the capsule is as much taller.
- [x] Test `Warlords.RTSUnits.Lift`, seen failing first; the same fight looked at before and after.

## Report

- `lift` in the file of a unit, applied where units are drawn; no clip was made again. Rules of flight and combat did not change.
- With `warlords.GpuUnits 0` (only for tests) a unit draws itself and has no lift.
- No independent reviewer.
