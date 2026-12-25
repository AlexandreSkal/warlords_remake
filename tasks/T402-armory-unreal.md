---
id: T402
title: The Dwarf Armory (Original, WBC2) into the Unreal game
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T402-armory-unreal
depends_on: [T380, T387, T394]
area: [art, gameplay]
scope: [art/models/dwarves/armory/**, content/art/dwarves/armory/**, unreal/scripts/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Buildings/WarBuildingsTest.cpp, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Hud/WarScreenTest.cpp, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Vision/WarSightTest.cpp, unreal/NOTES.md, PROGRESS.md, tasks/T402-armory-unreal.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Build an Armory in the game (B, then A) and approve model/assembled or leave a note
---

## Goal

Owner (2026-12-25, button in the Hub): put the approved Armory in the Unreal game, step `game`.

## Requirements

1. Three versions by distance, the construction driven by `Progress`, the colour of the side, simple shapes to walk round.
2. `import_building.py` serves this building too; the Citadel and the Tower do not change.
3. The match shows `/Game/Warlords/Armory/BP_Armory` by the name in `content/balance/`.
4. Pictures and a film from a real match in the Hub, as review. The step stays the owner's to mark.

## Acceptance checks

- [x] The shader moves every piece as `going_up.py` does
- [ ] Limits of `content/art/building-standard.json`
- [ ] Built in a match by keys and a true click
- [ ] Tests, also in the primary checkout
- [ ] `model/assembled` in the Hub for review
