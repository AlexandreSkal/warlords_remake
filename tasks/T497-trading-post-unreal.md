---
id: T497
title: The Dwarf Trading Post (Original, WBC2) into the Unreal game
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T497-trading-post-unreal
depends_on: [T452, T457, T480, T490]
area: [art, gameplay]
scope: [art/models/dwarves/trading-post/**, content/art/dwarves/trading-post/**, unreal/scripts/blender/export_trading_post.py, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Buildings/WarBuildingsTest.cpp, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Hud/WarScreenTest.cpp, unreal/NOTES.md, PROGRESS.md, tasks/T490-trading-post-going-up.md, tasks/T497-trading-post-unreal.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Build a Trading Post in the game (B, then P, with a Citadel of level 2) and approve model/assembled (VA01) or leave a note
---

## Goal

Owner (2026-12-26, button in the Hub): put the approved Trading Post in the Unreal game, step `game`.

## Requirements

1. Three versions by distance, the construction driven by `Progress`, the colour of the side, simple shapes, its own rubble.
2. `import_building.py` serves this building too; the Citadel does not change.
3. The match shows `/Game/Warlords/TradingPost/BP_TradingPost` by the name in `content/balance/`.
4. Pictures and a film from a real match in the Hub, as review. The step stays the owner's to mark.
