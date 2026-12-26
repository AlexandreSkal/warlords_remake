---
id: T450
title: The Dwarf Foundry (Original, WBC2) into the Unreal game
status: review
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

## Acceptance checks

- [x] The shader moves every piece as `going_up.py` does
- [x] Limits of `content/art/building-standard.json`
- [x] Built in a match by keys and a true click
- [x] Tests, also in the primary checkout
- [x] `model/assembled` in the Hub for review

## Implementer report

- `verify_site_move.py`: the shader is within 0.19 mm of `going_up.py` over 300 moments. Only the crane needed code, that of the
  clay Citadel with other numbers; the Citadel (levels 1 and 3 tried) still passes its own check.
- 8,450 / 4,225 / 1,520 triangles, one material; the building site has 88,801 and shows only while it is built.
- `import_building.py` did not change. The Armory, exported again, is the same but for 400 bytes of names and dates.
- `Buildings.Banners` failed without `BP_Foundry` and passes with it: the match finds it by its name, the ring of the dome has
  the colour of the side, no stand-in flags. `Hud.Screen.Build` takes the Foundry in hand by B, F and by the buttons.
- `play_match.sh --build` in the worktree: exit 0. A Foundry needs a Citadel first (`BUILD_NEEDS=citadel`).
- Tests: 156 of the 157 of `Warlords.Game` pass in the worktree and, after the merge, in the primary checkout, where the Foundry was
  imported and built in a match too. There `Battle.Big` failed once, because two editors ran side by side and fought for a cache
  file; alone it passes. Not run: `Hud.Screen.Upgrade`, which takes more than 20 GB of memory (see T444).
- The importer saved everything and then crashed while closing (signal 11); that editor was ended by hand.

Seen, not changed:

- Back and saw posts pass the plot by up to 0.9 m of the art (0.55 m in the match), as approved: units can walk through there.
- During the work the stock and the crane stand beside the plot, over what is there; they stop nobody.
- The wheel and the saw stand still in the finished building: no approved clip turns them.

Not measured: frame time with many of them. Not tried on `L_Westeros`.

## Review

No independent reviewer ran.
