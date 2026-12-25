---
id: T380
title: The Dwarven Tower (Original, WBC2) into the Unreal game
status: review
implementer: claude
reviewer: claude
branch: claude/T380-tower-dwarf-unreal
depends_on: [T356, T361, T364]
area: [art, gameplay]
scope: [art/models/dwarves/tower-dwarf/**, content/art/dwarves/tower-dwarf/**, unreal/scripts/**, unreal/WarlordsSpike/Source/WarlordsSpike/RTSBuilding.h, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Buildings/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Hud/WarScreenTest.cpp, unreal/NOTES.md, PROGRESS.md, tasks/T380-tower-dwarf-unreal.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Build a Tower in the game (B is for houses; W, then T, for the tower) and approve model/assembled or leave a note
---

## Goal

Owner (2026-12-25, button in the Hub): put the approved tower in the Unreal game, step `game`.

## Requirements

1. Three versions by distance, the construction driven by `Progress`, the colour of the side, simple shapes to walk round.
2. `import_building.py` serves this building too; the Citadel does not change.
3. The match shows `/Game/Warlords/DwarvenTower/BP_DwarvenTower` by the name in `content/balance/`.
4. Pictures and a film from a real match in the Hub, as review. The step stays the owner's to mark.

## Acceptance checks

- [x] The shader moves every piece as `going_up.py` does
- [x] Limits of `content/art/building-standard.json`
- [x] Built in a match by keys and a true click
- [x] Tests, also in the primary checkout
- [x] `model/assembled` in the Hub for review

## Implementer report

- `site_move.py` writes the movement of `going_up.py` as shader code; `verify_site_move.py`
  compares the two over 300 moments: 0.47 mm at worst.
- 9,058 / 4,529 / 1,630 triangles and one material; the building site has 40,511 and shows only
  while it is built. 5.0 x 5.0 x 11.7 m.
- The Citadel exports the same meshes as before (geometry, UV, normals, colours compared).
- Primary checkout, with no Unreal open there: built, imported, 164 tests ok, `--check` and
  `--build` exit 0. The screen tests build the tower by W, T and by the buttons.
- `model/assembled` v001 (VA01) in the Hub, for review: `in-game.png`, `in-match.png`,
  `in-game-stages.png`, `in-game.mp4`. The art step is not marked.

Seen, not changed:

- While it is built, the crane and the stock reach about 10 m, past the 6 x 6 m plot: next to a
  mine or another building they overlap it. It was seen beside a mine.
- The builder is not drawn while it works.

Not measured: frame time with many towers in a large battle. Not tried on `L_Westeros`.

## Review

No independent reviewer ran.
