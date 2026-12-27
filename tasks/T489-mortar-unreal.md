---
id: T489
title: The Dwarf Mortar (Original, WBC2) into the Unreal game
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T489-mortar-unreal
depends_on: [T452, T467, T479, T483]
area: [art, gameplay]
scope: [art/models/dwarves/mortar/**, content/art/dwarves/mortar/**, unreal/scripts/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Buildings/WarBuildingsTest.cpp, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Hud/WarScreenTest.cpp, unreal/NOTES.md, PROGRESS.md, tasks/T483-mortar-going-up.md, tasks/T489-mortar-unreal.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Build a Mortar in the game (W, then M, with a Citadel of level 3) and approve model/assembled (VA01) or leave a note
---

## Goal

Owner (2026-12-26, button in the Hub): put the approved Mortar in the Unreal game, step `game`.

## Requirements

1. Three versions by distance, the construction driven by `Progress`, the colour of the side, simple shapes, its own rubble.
2. `import_building.py` serves this building too; the Citadel does not change.
3. The match shows `/Game/Warlords/Mortar/BP_Mortar` by the name in `content/balance/`.
4. Pictures and a film from a real match in the Hub, as review. The step stays the owner's to mark.

## Acceptance checks

- [ ] The shader moves every piece as `going_up.py` does
- [ ] Limits of `content/art/building-standard.json`
- [ ] Built in a match by keys and a true click
- [ ] Tests, also in the primary checkout
- [ ] `model/assembled` in the Hub for review
