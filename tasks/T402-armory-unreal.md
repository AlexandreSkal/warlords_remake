---
id: T402
title: The Dwarf Armory (Original, WBC2) into the Unreal game
status: review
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
- [x] Limits of `content/art/building-standard.json`
- [x] Built in a match by keys and a true click
- [x] Tests, also in the primary checkout
- [x] `model/assembled` in the Hub for review

## Implementer report

- `verify_site_move.py`: the shader is within 0.41 mm of `going_up.py` over 300 moments.
- 10,480 / 5,239 / 1,886 triangles, one material; the building site has 79,883 and shows only while it is built.
- The Tower exports the same as before (its files differ in 141 bytes of 2 and 12 MB; same `building.json`). The export of
  the Citadel and its rules in `import_building.py` were not touched.
- `Buildings.Banners` failed without `BP_Armory` and passes with it. `Hud.Screen.Build` takes the Armory in hand by B, A
  and by the buttons.
- Primary checkout, with no Unreal open there: built, imported, `--build` exit 0. The first run of `Warlords.Game` failed in
  `Vision.Memory`, which counted only buildings of plain shapes; the test now counts those with a model. Then 153 tests ok.
- `model/assembled` v001 (VA01) in the Hub, for review. The art step is not marked.

Seen, not changed:

- The two weapon racks stand on cells the footprint leaves free, so units can walk through them.
- The colour of the side is only on the door frame: from behind it does not show. `flags` in `export_armory.py` would add
  the stand-in flags.
- `WhyNotPlace` lets any own builder stand on the plot, but only the one who builds goes inside: the hero stayed in the work.
- While it is built the stock lies up to 17 m from the middle and the crane reaches 14 m, over what stands near.

Not measured: frame time with many of them. Not tried on `L_Westeros`.

## Review

No independent reviewer ran.
