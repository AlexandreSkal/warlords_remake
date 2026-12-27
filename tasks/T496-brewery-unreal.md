---
id: T496
title: The Dwarf Brewery (Original, WBC2) into the Unreal game
status: review
implementer: claude
reviewer: claude
branch: claude/T496-brewery-unreal
depends_on: [T452, T478, T488]
area: [art, gameplay]
scope: [art/models/dwarves/brewery/**, content/art/dwarves/brewery/**, unreal/scripts/blender/export_brewery.py, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Buildings/WarBuildingsTest.cpp, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Hud/WarScreenTest.cpp, unreal/NOTES.md, PROGRESS.md, tasks/T488-brewery-going-up.md, tasks/T496-brewery-unreal.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Build a Brewery in the game (B, then B, with a Citadel of level 3) and approve model/assembled (VA01) or leave a note
---

## Goal

Owner (2026-12-26, button in the Hub): put the approved Brewery in the Unreal game, step `game`.

## Requirements

1. Three versions by distance, the construction driven by `Progress`, the colour of the side, simple shapes, its own rubble.
2. `import_building.py` serves this building too; the Citadel does not change.
3. The match shows `/Game/Warlords/Brewery/BP_Brewery` by the name in `content/balance/`.
4. Pictures and a film from a real match in the Hub, as review. The step stays the owner's to mark.

## Acceptance checks

- [x] The shader moves every piece as `going_up.py` does
- [x] Limits of `content/art/building-standard.json`
- [x] Built in a match by keys and a true click
- [x] Tests
- [x] `model/assembled` in the Hub for review
- [x] Imported and tested in the primary checkout

## Implementer report

- `verify_site_move.py`: at most 0.17 mm off over 300 moments.
- 10,273 / 5,136 / 1,850 triangles, one material; the building site has 68,733 and shows only while it is built. Rubble: 7,000.
- `import_building.py` and the Citadel did not change, nor did any game code: `WarBuildingLook::ClassOf` found `BP_Brewery` by its name.
- The arch of the door was not marked as of the side during the work, so it would have stayed blue for a red player. `going_up.py` marks it
  now; nothing else in the work changed (every other array of the `.npz` is the same).
- `Buildings.Banners` failed without the model and passes with it. `Hud.Screen.Build` takes the Brewery in hand by B, B and by the
  buttons; the game had that already.
- In a match: built by its keys and a true click, blue and red side, two units sent across went round it, razed by its key: dust,
  then its own rubble.

Seen, not changed:

- The door looks to the left in the start view of the match, turned 45 degrees against that of the concepts, for every building. So the
  colour of the side is seen from its edge only. R turns the building while it is placed.
- The sun of the match makes the shingles paler than in the approved picture.
- The hall passes its 7 x 5 cells a little in front and behind, as approved. Units pass through the thin rail, and crane and
  stock stop nobody during the work. No Smiths are seen at the work.

Not measured: frame time with many of them. Not tried on `L_Westeros`.

## Validation results

In the worktree: 158 of the 159 `Warlords.Game` tests pass, run in parts (`EyrieUpgrade` alone needs over 12 GB). Not run:
`Hud.Screen.Upgrade` (the Citadel), which takes over 20 GB (T444). `play_match.sh --build` passes. All 322 Hub tests pass.

In the primary checkout, after the merge (assets copied from the worktree, built there): the same 158 of 159 pass, and `--build` too.
`Computer.Level.Attack` and `Voice.News` failed once, only because several Unreals started together wanted the same
`CachedAssetRegistry` file; run again, twice each, they pass.

## Review

No independent reviewer ran.
