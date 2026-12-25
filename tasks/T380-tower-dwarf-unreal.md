---
id: T380
title: The Dwarven Tower (Original, WBC2) into the Unreal game
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T380-tower-dwarf-unreal
depends_on: [T356, T361, T364]
area: [art, gameplay]
scope: [art/models/dwarves/tower-dwarf/**, content/art/dwarves/tower-dwarf/**, unreal/scripts/**, unreal/WarlordsSpike/Source/WarlordsSpike/RTSBuilding.h, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Buildings/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Hud/WarScreenTest.cpp, unreal/NOTES.md, PROGRESS.md, tasks/T380-tower-dwarf-unreal.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Build a Tower in the game (B is for houses; W, then T, for the tower) and approve model/assembled or leave a note
---

## Goal

Owner (2026-12-25, button in the Hub): put the approved tower in the Unreal game, step `game`.

## Requirements

1. Three versions by distance, the construction driven by `Progress`, the colour of the side, simple shapes to walk round.
2. `import_building.py` serves this building too; the Citadel does not change.
3. The match shows `/Game/Warlords/DwarvenTower/BP_DwarvenTower` by the name in `content/balance/`.
4. Pictures and a film from a real match in the Hub, as review. The step stays the owner's to mark.

## Acceptance checks

- [ ] The shader moves every piece as `going_up.py` does
- [ ] Limits of `content/art/building-standard.json`
- [ ] Built in a match by keys and a true click
- [ ] Tests, also in the primary checkout
- [ ] `model/assembled` in the Hub for review

## Implementer report

## Review
