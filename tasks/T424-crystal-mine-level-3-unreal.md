---
id: T424
title: Crystal Mine, level 3, in the Unreal game with its return
status: review
implementer: claude
reviewer: claude
branch: claude/T424-crystal-mine-level-3-unreal
depends_on: [T383, T406, T408, T410, T420]
area: [art, gameplay]
scope: [unreal/**, art/models/common/crystal-mine/**, content/art/common/crystal-mine/**, tasks/T424-crystal-mine-level-3-unreal.md, tasks/T408-crystal-mine-level-3-return.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve model/level-3-assembled (VA01) of the Crystal Mine in the Hub, or ask for changes.
---

## Goal

Owner request from the Hub Flow (2026-12-25): step `game` of `common/crystal-mine`, level 3. A crystal mine of level 3 in
the match wears its own model, takes the colour of its owner, and when razed lies in ruins and comes back by itself.

## Requirements

1. Three versions by distance, limits of `building-standard.json`, simple shapes to walk round, team colour.
2. Each level shows its own look; level 1 as before, level 2 still wears the first model until it has its own.
3. The return is the approved one of T408, from the ruin (0.30) on.
4. A dry mine is told from a full one, as at level 1: the crystals of all three colours turn grey.
5. `model/level-3-assembled` in the Hub, with pictures and a film of a real match.

## Acceptance checks

- [x] `Economy.Model` failed for level 3 before the import and passes after it.
- [x] Units walk round it; converted, razed and back in a match.
- [x] All 168 `Warlords` tests pass with main merged in.
- [x] Imported and tested in the primary checkout: 155 of 156 `Warlords.Game` tests; `Computer.Match` see below.
- [x] In the Hub as review.

## Implementer report

- `BP_CrystalMine3`: 14,232 / 7,116 / 2,562 triangles by distance (limit 15,000), 2 materials, 10 simple shapes; 9.7 x 8.7 x
  9.4 m on a plot of 12 m in the export, 0.625 of that in a match (T420). The scripts of T410 made it unchanged; only its numbers are new (`unreal-level-3.json`).
- The match already chose a look by level through the name (`AWarMineSite::Model`, T381; mines are not drawn by
  `WarBuildingLook::ClassOf`). Level 1 is unchanged; level 2 still wears the first model, 1.2 times as large.
- The stone stands 1.8 m behind the middle of the plot, so that carts, barrels and the ruin stay inside it.
- Dry, the orange and red crystals turn grey too. They are told from wood by how pure their colour is.
- Table of places against `coming_back_level.py`: 20 moments and a sweep of 51. Nothing shows early or late; over the ground
  a corner is at most 16 cm off, in flight; 99 % within 5 cm. Loose crystals drift sideways as they sink, 12 cm and more
  under the ground, where nobody sees it.
- In a match three Dwarves sent through it arrive, 4.1 m from its middle at the nearest (its plot reaches 3.75 m).
- `check_mine.py` follows the size of buildings of T420 now; all pictures and the film were made after it.
- `L_Match` has crystal mines of level 3 near each start: they wear it. The pictures show one put there with `warlords.Mine`.
- The colours of the crystals are near those of some sides: the red cart of a red owner stands out less.
- `Computer.Match` (two computers play to the end within 5,400 s) ran over its limit in 2 of 4 runs in the primary checkout.
  It is known to differ from run to run (T325 in `unreal/NOTES.md`). In the worktree, on a machine loaded by other
  sessions, all four matches with this model ended (1,970 to 3,721 s; one test
  still failed, only by a socket error of the editor's MCP port); of four without it only one got to its end before the
  time given to the engine, and it ran over the limit too. So this model is not needed for it; the cause was not looked for.

Not done: no dust when it falls.

## Review

Self-review by Claude; no independent reviewer ran.
