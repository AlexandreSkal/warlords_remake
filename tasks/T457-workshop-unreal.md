---
id: T457
title: The Dwarf Workshop (Original, WBC2) into the Unreal game
status: in_progress
implementer: claude
reviewer: claude
branch: claude/T457-workshop-unreal
depends_on: [T402, T443, T449, T450, T452]
area: [art, gameplay]
scope: [art/models/dwarves/workshop/**, content/art/dwarves/workshop/**, unreal/scripts/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Buildings/WarBuildingsTest.cpp, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Hud/WarScreenTest.cpp, unreal/NOTES.md, PROGRESS.md, tasks/T449-workshop-going-up.md, tasks/T457-workshop-unreal.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Build a Workshop in the game (Citadel of level 2, then B and W) and approve model/assembled or leave a note
---

## Goal

Owner (2026-12-26, button in the Hub): put the approved Workshop in the Unreal game, step `game`.

## Requirements

1. Three versions by distance, the construction driven by `Progress`, the colour of the side, simple shapes to walk round, its own rubble.
2. `import_building.py` serves this building too; the other buildings do not change.
3. The match shows `/Game/Warlords/Workshop/BP_Workshop` by the name in `content/balance/`.
4. Pictures and a film from a real match in the Hub, as review. The step stays the owner's to mark.

## Acceptance checks

- [ ] The shader moves every piece as `going_up.py` does
- [ ] Limits of `content/art/building-standard.json`
- [ ] Built in a match by keys and a true click
- [ ] Tests, also in the primary checkout
- [ ] `model/assembled` in the Hub for review
