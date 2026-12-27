---
id: T503
title: The Dwarf College (Original, WBC2) into the Unreal game
status: review
implementer: claude
reviewer: claude
branch: claude/T503-college-unreal
depends_on: [T452, T487, T498]
area: [art, gameplay]
scope: [art/models/dwarves/college/**, art/models/dwarves/mortar/site_move.py, content/art/dwarves/college/**, unreal/scripts/blender/export_college.py, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Buildings/WarBuildingsTest.cpp, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Hud/WarScreenTest.cpp, unreal/NOTES.md, PROGRESS.md, tasks/T498-college-going-up.md, tasks/T503-college-unreal.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Build a College in the game (B, then O, with a Citadel of level 4) and approve model/assembled (VA01) or leave a note
---

## Goal

Owner (2026-12-27, button in the Hub): put the approved College in the Unreal game, step `game`.

## Requirements

1. Three versions by distance, the construction driven by `Progress`, the colour of the side, simple shapes, its own rubble.
2. `import_building.py` serves this building too; the Citadel does not change.
3. The match shows `/Game/Warlords/College/BP_College` by the name in `content/balance/`.
4. Pictures and a film from a real match in the Hub, as review. The step stays the owner's to mark.

## Acceptance checks

- [x] The shader moves every piece as `going_up.py` does
- [x] Limits of `content/art/building-standard.json`
- [x] Built in a match by keys and a true click
- [x] Tests
- [x] `model/assembled` in the Hub for review
- [x] Imported and tested in the primary checkout

## Implementer report

- `verify_site_move.py`: at most 0.02 mm off over 300 moments.
- 8,938 / 4,469 / 1,609 triangles, one material; the building site has 98,952 and shows only while it is built. Rubble: 7,000.
- `import_building.py`, the Citadel and the game code did not change: `WarBuildingLook::ClassOf` found `BP_College` by its name.
- `mortar/site_move.py` learned a mast that grows, for the College; the code it writes for the Mortar is the same, byte for byte.
- `Buildings.Banners` failed without the model and passes with it. `Hud.Screen.Build` takes the College in hand by B, O and by the
  buttons; the game had that already.
- In a match: built by its keys and a true click, blue and red side, two units sent across went round it, razed by its key: dust,
  then its own rubble.

Seen, not changed:

- Units pass through the low rails at the door, and crane and stock stop nobody during the work. No Smiths are seen at the work.
- The files of the work come from the `.npz` of T498: a new `places` run gave one that `mesh` cannot read (README of the model).

Not measured: frame time with many of them. Not tried on `L_Westeros`.

## Validation results

In the worktree: 158 of the 159 `Warlords.Game` tests pass, run in parts. Not run: `Hud.Screen.Upgrade` (the Citadel), which takes
over 20 GB (T444). `play_match.sh --build` passes.

In the primary checkout, after the merge (assets copied from the worktree, built there): the same 158 of 159 pass, and `--build` too.
All 322 Hub tests pass there.

## Review

No independent reviewer ran.
