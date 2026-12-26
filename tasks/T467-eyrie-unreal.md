---
id: T467
title: The Dwarf Eyrie (Original, WBC2) into the Unreal game, levels 1 to 3
status: review
implementer: claude
reviewer: claude
branch: claude/T467-eyrie-unreal
depends_on: [T436, T451, T452, T456, T457]
area: [art, gameplay]
scope: [art/models/dwarves/eyrie/**, content/art/dwarves/eyrie/**, unreal/scripts/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Buildings/WarBuildingsTest.cpp, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Hud/WarScreenTest.cpp, unreal/NOTES.md, PROGRESS.md, tasks/T456-eyrie-going-up.md, tasks/T467-eyrie-unreal.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/assembled, model/level-2-assembled and model/level-3-assembled of the Eyrie in the Hub (VA01 of each) and approve or leave a note
---

## Goal

Owner (2026-12-26, button in the Hub): put the approved Eyrie in the Unreal game, step `game`, and in the same run levels 2 and 3.

## Requirements

1. Three versions by distance, the construction driven by `Progress`, the colour of the side, simple shapes, its own rubble.
2. The match shows each level with its own look and raises it piece by piece; cancelled, it goes back.
3. Pictures and films of a real match in the Hub, as review. The step stays the owner's to mark. The Citadel does not change.

## Acceptance checks

- [x] The shader moves every piece as `going_up.py` and `upgrades.py` do
- [x] Limits of `content/art/building-standard.json`
- [x] Built and raised in a match by keys and true clicks
- [x] Tests in the worktree
- [x] Imported and tested in the primary checkout
- [x] The three slots in the Hub for review

## Implementer report

- `verify_site_move.py`: at most 0.02 mm off over 300 moments, for the construction and both upgrades. New in the shader: the
  crane follows a list of places (`work.Hook`) and not equal rounds.
- 11,317 / 5,659 / 2,038 triangles at level 1, 9,980 / 4,989 / 1,797 at level 2, 13,215 / 6,608 / 2,378 at level 3; one
  material each. The works have 74,361, 49,437 and 56,236 and show only while they last.
- `WarBuildingLook::ClassOf` chose by level already (T419) and `import_building.py` did not change: no game code changed.
- `building_fbx.wrapped` holds the simple shapes `export_citadel_wbc2.py` made itself; same code, nothing of the Citadel was
  exported or imported again.
- `Buildings.Banners` and the new `Hud.Screen.EyrieUpgrade` failed without the models and pass with them. The second shares its
  code (`RaiseThrough`) with `Hud.Screen.Upgrade` of the Citadel: key and button, cancelled, asked for again, the new level.
- `play_match.sh --build` and `--raise` (now also for other buildings) in the worktree: all steps ok. Level 3 razed by its key:
  dust, then its own rubble.

Seen, not changed:

- The hood of level 3 passes the plot by 0.8 m in the match at the back, about 2 m up. A unit close behind the Eyrie is
  hidden by it, as behind every high building, and a click there finds the Eyrie.
- During the work crane and stock stand beside the plot and stop nobody. No Smiths work on it.

Not measured: frame time with many of them. Not tried on `L_Westeros`.

## Validation results

In the worktree 158 of the 159 `Warlords.Game` tests pass. `Hud.Screen.Upgrade` (the Citadel) was only run up to level 2, for it takes
over 20 GB of memory (T444): all its checks up to there pass.
Primary checkout, after the merge: assets copied from the worktree, built; 157 of the 158 tests (without that one) passed in one run.
`Computer.Match` was marked failed for an error of the editor's MCP socket (port 8000); run alone it passes. In a match there two
units sent through the Eyrie of level 3 went round behind it and arrived, and it was razed. All 322 Hub tests pass.

## Review

No independent reviewer ran.
