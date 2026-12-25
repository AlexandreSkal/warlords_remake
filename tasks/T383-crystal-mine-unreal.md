---
id: T383
title: Crystal Mine, level 1, in the Unreal game with its return
status: review
implementer: claude
reviewer: claude
branch: claude/T383-crystal-mine-unreal
depends_on: [T357, T374, T381]
area: [art, gameplay]
scope: [unreal/**, art/models/common/crystal-mine/**, content/art/common/crystal-mine/**, tasks/T383-crystal-mine-unreal.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve model/assembled of the Crystal Mine in the Hub, or ask for changes.
---

## Goal

Owner request from the Hub Flow (2026-12-25): step `game` of `common/crystal-mine`, level 1 only. The mine stands in the
match in place of the plain shapes, takes the colour of its owner, and when razed lies in ruins and comes back by itself.

## Context

- The way of the Ore Mine (T381): `AWarMineSite` wears `BP_CrystalMine`; `export_mine.py`, `import_mine.py`, `check_mine.py`.
- T384 (Gold Mine) and T386 (Quarry) work on the same scripts at the same time.
- Nothing in this mine glows and it has no lamp. `Economy.Look` used it as the mine without a model.

## Requirements

1. Three versions by distance, limits of `building-standard.json`, simple shapes to walk round.
2. The return is driven by `Progress` and matches the approved one; the ruin is 0.30.
3. A dry mine can be told from a full one, as with the plain shapes: its crystals turn grey.
4. The other mines look and work as before.
5. `in-game-stages.png`, and `model/assembled` with pictures and a film of a real match.

## Acceptance checks

- [x] `Economy.Model` failed for crystal before the import and passes after it; all `Warlords` tests pass.
- [x] Units walk round it; a razed mine comes back in a match.
- [x] In the Hub as review.

## Implementer report

- `BP_CrystalMine`: 11,458 / 5,729 / 2,063 triangles by distance, 2 materials, 6 simple shapes; 9.7 x 7.7 x 9.4 m.
- Table of places against `coming_back.py` at 17 moments: 99 % of the corners within 2.1 cm, the worst 13.5 cm in flight;
  in one moment (0.92) six corners of 12,578 show early or late.
- A dry mine: grey crystals (`dull`), told by their colour in the picture. This is new, not in the approved art.
- Levels 2 and 3 have no model yet and wear this one, larger. `L_Match` and `L_Westeros` have only level 3 of it, so the
  pictures show one of level 1 put there with `warlords.Mine`.
- `Economy.Look` now asks for the plain shapes with `warlords.PlainMines`.
- In a match three Dwarves sent through it walk round it and arrive; ruin, return and colours seen in pictures.
- All 165 `Warlords` tests pass with T384, T386, T388 and T389 merged in. In runs side by side one test each failed because
  engines of one checkout cannot write the same cache file (`CachedAssetRegistry`) at once; run after each other they pass.
- `unreal/scripts/blender/export_mine.py` makes the same table before and after the merge with the other mines.

- Imported and tested (`Warlords.Game`, 153 tests) in the primary checkout too.

Not done: no independent critic ran. No dust when it falls.

## Review
