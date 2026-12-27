---
id: T489
title: The Dwarf Mortar (Original, WBC2) into the Unreal game
status: review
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

- [x] The shader moves every piece as `going_up.py` does
- [x] Limits of `content/art/building-standard.json`
- [x] Built in a match by keys and a true click
- [x] Tests, also in the primary checkout
- [x] `model/assembled` in the Hub for review

## Implementer report

- `verify_site_move.py`: at most 0.01 mm off over 300 moments. The crane follows the table of `going_up.py`.
- 7,369 / 3,684 / 1,327 triangles, one material; the building site has 78,094 and shows only while it is built. Rubble: 7,000.
- New in the shared scripts, used only by this building: a load in the crane that also takes the colour of the side
  (`hung`, `also`). For the others the shader text stays the same; the Citadel was not exported or imported again.
- The match found `BP_Mortar` by its name (`WarBuildingLook::ClassOf`): no game code changed.
- `Buildings.Banners` failed without the model and passes with it. `Hud.Screen.Build` takes the Mortar in hand by W, M and by
  the buttons; it passed at once, because the card was there already.
- In a match: built by its keys and a true click, blue and red side, two units sent across went round it, razed by its key: dust,
  then its own rubble.
- The pictures come out of the approved `mortar-light.glb` (JPEG, quality 90), since the files of the bake were gone.

Seen, not changed:

- It does not shoot: no building does yet (`construction/splash-tower` in the mechanics map, decision `later`).
- In the match the machine stands level on the screen, and the approved picture shows it askew: the start view of the match is
  turned 45 degrees against that of the concepts, for every building.
- The spikes and beams pass the plot by 0.2 m of the art, as approved. During the work crane and stock stand beside the plot and
  stop nobody. No Smiths are seen at the work.

Not measured: frame time with many of them. Not tried on `L_Westeros`.

## Validation results

In the worktree and, after the merge, in the primary checkout (assets copied from the worktree, built there): 158 of the 159
`Warlords.Game` tests pass, run in parts. Not run: `Hud.Screen.Upgrade` (the Citadel), which takes over 20 GB of memory (T444).
`play_match.sh --build` passes in both. All 322 Hub tests pass.

## Review

No independent reviewer ran.
