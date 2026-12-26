---
id: T447
title: Gold Mine, level 2, in the Unreal game with its return
status: review
implementer: claude
reviewer: claude
branch: claude/T447-gold-mine-level-2-unreal
depends_on: [T384, T417, T420, T430, T441]
area: [art, gameplay]
scope: [unreal/**, art/models/common/gold-mine/**, content/art/common/gold-mine/**, tasks/T447-gold-mine-level-2-unreal.md, tasks/T441-gold-mine-level-2-return.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve model/level-2-assembled (VC01) of the Gold Mine in the Hub, or ask for changes.
---

## Goal

Owner request from the Hub Flow (2026-12-26): step `game` of `common/gold-mine`, level 2. A gold mine of level 2 in the
match wears its own model, takes the colour of its owner, and when razed lies in ruins and comes back by itself.

## Requirements

1. Three versions by distance, limits of `building-standard.json`, simple shapes to walk round, team colour.
2. Each level shows its own look; levels 1 and 3 as before.
3. The return is the approved one of T441, from the ruin (0.30) on.
4. `model/level-2-assembled` in the Hub, with pictures and a film of a real match.

## Acceptance checks

- [x] `Economy.Model` failed for level 2 before the import and passes after it.
- [x] Units walk round it; converted, razed and back in a match.
- [x] Imported and tested in the primary checkout.
- [x] In the Hub as review.

## Implementer report

- `BP_GoldMine2`: 14,172 / 7,085 / 2,551 triangles by distance (limit 15,000), 2 materials, 7 simple shapes; 9.4 x 11.4 x
  10.6 m on a plot of 12 m in the export, 0.625 of that in a match (T420).
- The match already chose a look by level through the name (`AWarMineSite::Model`, T381; mines are not drawn by
  `WarBuildingLook::ClassOf`), so no game code changed. The assets of levels 1 and 3 were not touched.
- `export_mine.py` took `coming_back_level.py`, the return of level 3, for every level; now a level with a file of its own has that one.
- Table of places against `coming_back_level_2.py`, 51 moments: nothing shows early or late; over the ground a corner is at
  most 19 cm off, in flight. Under the ground some drift more, where nobody sees it.
- In a match three Dwarves sent through it arrive, 4.2 m from its middle at the nearest (its plot reaches 3.75 m).
- `L_Match` has gold mines of level 2: they wear it. The pictures show one put there with `warlords.Mine`.
- A dry one looks like a full one, as at levels 1 and 3. No dust when it falls.

## Validation results

`Economy.Model` failed first ("level 2 of the Gold Mine has its own") and passes with the model. In the worktree 156 of 157
`Warlords.Game` tests ran and pass; `Hud.Screen.Upgrade` was not run (over 20 GB of memory, T444). In the primary checkout, after
the merge, 155 of the same 156; `Computer.Match` failed once, with two engines open on the checkout, and passed twice when
repeated. It is known to differ from run to run (T424); the cause of this failure was not looked for further.

## Review

Self-review by Claude; no independent reviewer ran.
