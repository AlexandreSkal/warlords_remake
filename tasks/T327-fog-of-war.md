---
id: T327
title: Fog of war
status: in-progress
implementer: claude
reviewer: codex
branch: claude/T327-fog-of-war
depends_on: [T248]
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/Vision/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Hud/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/WarPlayerController*, unreal/WarlordsSpike/Source/WarlordsSpike/Game/WarGameMode*, content/mechanics/sight.json, content/mechanics-map/vision.json, unreal/scripts/**, unreal/NOTES.md]
validation: [unit, manual]
critics: [critic-gameplay]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

The player sees only what the own side sees: unknown land black, known land
dark without enemy units, seen land clear, as in WBC2.

## Context

Cards in `content/mechanics-map/vision.json`: sight by View (T248, 30, 31), fog,
cliffs hide their top (T248, 10), minimap. T272 (branch
`claude/T272-range-and-sight`, in review, NOT in main, another session) already
holds the WBC2 sight tables in `content/mechanics/sight.json` and
`UWarCombat::Sees`. Read it with `git show`; take its `sight.json` word for word
so that both merge, and do not take its range changes.

## Requirements

1. A `UWarSight` subsystem in `Game/Vision/`: a grid per side (seen now, known),
   worked out a few times a second on the server, asked by `Sees(Side, Body)` and
   `Sees(Side, Place)`.
2. Sight as decided; who stands below a cliff does not see its top, slopes do not
   block, buildings see by their level.
3. Enemy units out of sight are not drawn, not clickable, not targets of the
   player's orders and not heard. Enemy buildings and mines seen before stay as
   last seen. The view and the minimap show black, dark and clear, with a soft edge.
4. The computer plays as now; say in the card what it knows.
5. Options of the map address for tests and films (`?Fog=none`); existing check
   scripts keep working. After the match everything shows.

## Acceptance checks

- [ ] Tests of radius, cliff, memory of buildings and click on the unseen failed before and pass after.
- [ ] Pictures of the match, looked at.
- [ ] Cost with 1,600 units measured.

## Implementer report

## Review
