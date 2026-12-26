---
id: T450
title: The Dwarf Foundry (Original, WBC2) into the Unreal game
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T450-foundry-unreal
depends_on: [T402, T434, T442]
area: [art, gameplay]
scope: [art/models/dwarves/foundry/**, art/models/dwarves/citadel-wbc2/site_move.py, content/art/dwarves/foundry/**, unreal/scripts/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Buildings/WarBuildingsTest.cpp, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Hud/WarScreenTest.cpp, unreal/NOTES.md, PROGRESS.md, tasks/T442-foundry-going-up.md, tasks/T450-foundry-unreal.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Build a Foundry in the game (B, then F) and approve model/assembled or leave a note
---

## Goal

Owner (2026-12-26, button in the Hub): put the approved Foundry in the Unreal game, step `game`.

## Requirements

1. Three versions by distance, the construction driven by `Progress`, the colour of the side, simple shapes to walk round.
2. `import_building.py` serves this building too; the Citadel, the Tower and the Armory do not change.
3. The match shows `/Game/Warlords/Foundry/BP_Foundry` by the name in `content/balance/`.
4. Pictures and a film from a real match in the Hub, as review. The step stays the owner's to mark.
