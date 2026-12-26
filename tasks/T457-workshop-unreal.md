---
id: T457
title: The Dwarf Workshop (Original, WBC2) into the Unreal game
status: review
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

- [x] The shader moves every piece as `going_up.py` does
- [x] Limits of `content/art/building-standard.json`
- [x] Built in a match by keys and a true click
- [x] Tests, also in the primary checkout
- [x] `model/assembled` in the Hub for review

## Implementer report

- `verify_site_move.py`: the shader is within 0.19 mm of `going_up.py` over 300 moments. Its code is that of the Foundry with
  the numbers of this crane; the hoist and the chimneys go in hops of copies.
- 8,345 / 4,173 / 1,503 triangles, one material; the building site has 82,589 and shows only while it is built.
- `import_building.py` did not change, and no other building was exported or imported again.
- `Buildings.Banners` failed without `BP_Workshop` and passes with it: the match finds it by its name, the bands of the chimneys
  have the colour of the side, no stand-in flags. `Hud.Screen.Build` takes the Workshop in hand by B, W and by the buttons.
- `play_match.sh --build` in the worktree: built by keys and a true click. `BUILD_NEEDS="citadel 2"` is new: a Workshop needs a
  Citadel of level 2. A second match built it turned once and razed it by the button of the panel: dust, then its own rubble.
- `make_rubble.py --no-rods` is new: made as thick as a wall, the weapon racks were lumps. Without it nothing changes.
- Tests: 157 of the 158 of `Warlords.Game` pass in the worktree, and the 322 of the Hub. Not run: `Hud.Screen.Upgrade`, which
  takes more than 20 GB of memory (see T444).
- Primary checkout, after the merge: built, imported, and built in a match too; 156 of the same 157 passed in one go.
  `Battle.Big` failed there because two editors ran side by side and fought for a cache file (as in T450); alone it passes.

Seen, not changed:

- The concept has a lamp inside that lights the clay behind the slit of the dome. The game has none, so it is darker there, most
  of all when the building is turned. A lamp of the game casts no shadow and would shine through the walls.
- One weapon rack passes the plot by 0.5 m of the art (0.3 m in the match), as approved: units can walk through its end.
- During the work the stock, the crane and the hoist stand beside the plot, over what is there; they stop nobody.

Not measured: frame time with many of them. Not tried on `L_Westeros`.

## Review

No independent reviewer ran.
