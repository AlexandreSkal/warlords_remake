---
id: T463
title: Crystal Mine, level 2, in the Unreal game with its return
status: review
implementer: claude
reviewer: claude
branch: claude/T463-crystal-mine-level-2-unreal
depends_on: [T383, T420, T424, T453, T458]
area: [art, gameplay]
scope: [unreal/**, art/models/common/crystal-mine/**, content/art/common/crystal-mine/**, tasks/T463-crystal-mine-level-2-unreal.md, tasks/T458-crystal-mine-level-2-return.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve model/level-2-assembled (VA01) of the Crystal Mine in the Hub, or ask for changes.
---

## Goal

Owner request from the Hub Flow (2026-12-26): step `game` of `common/crystal-mine`, level 2. A crystal mine of level 2 in
the match wears its own model, takes the colour of its owner, and when razed lies in ruins and comes back by itself.

## Requirements

1. Three versions by distance, limits of `building-standard.json`, simple shapes to walk round, team colour.
2. Each level shows its own look; levels 1 and 3 as before.
3. The return is the approved one of T458, from the ruin (0.30) on.
4. A dry mine is told from a full one: the violet and the orange crystals turn grey.
5. `model/level-2-assembled` in the Hub, with pictures and a film of a real match.

## Acceptance checks

- [x] `Economy.Model` failed for level 2 before the import and passes after it.
- [x] Units walk round it; converted, razed and back in a match.
- [x] In the primary checkout too, built and tested there.
- [x] In the Hub as review.

## Implementer report

- `BP_CrystalMine2`: 13,530 / 6,764 / 2,436 triangles by distance (limit 15,000), 2 materials, 8 simple shapes; 9.7 x 8.6 x
  9.4 m on a plot of 12 m in the export, 0.625 of that in a match (T420). Its numbers are those of level 3 without the red cart.
- The match already chose a look by level through the name (`AWarMineSite::Model`, T381; mines are not drawn by
  `WarBuildingLook::ClassOf`), so no game code changed. The assets of levels 1 and 3 were not touched.
- `coming_back_level_2.py` now hands on `one`, which `export_mine.py` asks for; the way of the pieces is unchanged.
- Table of places against `coming_back_level_2.py`, 51 moments: nothing shows early or late; over the ground a corner is at
  most 16 cm off, in flight; 99 % within 5 cm. Under the ground some drift more, where nobody sees it.
- In a match three Dwarves sent through it arrive, 4.1 m from its middle at the nearest (its plot reaches 3.75 m).
- No map has a crystal mine of level 2 yet: those of `L_Match` and `L_Westeros` are all level 3. The pictures show one put
  there with `warlords.Mine`. `check_mine.py` now runs for a level that no map has.
- No dust when it falls.

## Validation results

`Economy.Model` failed first ("level 2 of the Crystal Mine has its own") and passes with the model. In the worktree all 157
`Warlords.Game` tests that ran pass; `Hud.Screen.Upgrade` was not run (over 20 GB of memory, T444).
In the primary checkout, after the merge and with the imported assets copied from this worktree, the same 157 pass. The mine
was also seen there in a match: units walk round it, blue, red, dry.

## Review

Self-review by Claude; no independent reviewer ran.
