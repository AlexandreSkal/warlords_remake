---
id: T497
title: The Dwarf Trading Post (Original, WBC2) into the Unreal game
status: review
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

## Acceptance checks

- [x] The shader moves every piece as `going_up.py` does
- [x] Limits of `content/art/building-standard.json`
- [x] Built in a match by keys and a true click
- [x] Tests, also in the primary checkout
- [x] `model/assembled` in the Hub for review

## Implementer report

- `verify_site_move.py`: at most 0.14 mm off over 300 moments.
- 7,082 / 3,541 / 1,274 triangles, one material; the building site has 75,216 and shows only while it is built. Rubble: 6,999.
- The importer did not change, and the Citadel was not exported or imported again. The match found `BP_TradingPost` by its name
  (`WarBuildingLook::ClassOf`): no game code changed, only tests.
- `Buildings.Banners` failed without the model and passes with it. `Hud.Screen.Build` takes it in hand by B, P and by the buttons;
  that worked before too, because the card was there already.
- In a match: built by its keys and a true click, blue and red side, a RuneLord sent to the other side went round it, razed by its key:
  dust, then its own rubble.

Seen, not changed:

- The model passes its plot by at most 0.35 m in the match (edge of a roof, a peg of the awning).
- Units do not enter the yard: the footprint of the balance closes it.
- In the start view the yard looks to the left and the right wing hides the door. R turns the building before it is placed.
- During the work crane and stock stand beside the plot and stop nobody. No Smiths are seen at the work.

Not measured: frame time with many of them. Not tried on `L_Westeros`.

## Validation results

- Primary checkout, after the merge (assets copied from the worktree, built there): 158 of the 159 `Warlords.Game` tests pass, run in
  parts. Not run: `Hud.Screen.Upgrade` (the Citadel), which takes over 20 GB of memory (T444). `play_match.sh --build` passes.
- Worktree: 157 pass and `play_match.sh --build` too. `Hud.Screen.EyrieUpgrade` was stopped there by a limit of 8 GB of memory; with
  12 GB it passes in the primary checkout.
- All 322 Hub tests pass.

## Review

No independent reviewer ran.
