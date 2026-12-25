---
id: T417
title: Gold Mine, level 3, in the Unreal game with its return
status: review
implementer: claude
reviewer: claude
branch: claude/T417-gold-mine-level-3-unreal
depends_on: [T384, T397, T407, T410]
area: [art, gameplay]
scope: [unreal/**, art/models/common/gold-mine/**, content/art/common/gold-mine/**, tasks/T417-gold-mine-level-3-unreal.md, tasks/T407-gold-mine-level-3-return.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve model/level-3-assembled (VC01) of the Gold Mine in the Hub, or ask for changes.
---

## Goal

Owner request from the Hub Flow (2026-12-25): step `game` of `common/gold-mine`, level 3. A gold mine of level 3 in the
match wears its own model, takes the colour of its owner, and when razed lies in ruins and comes back by itself.

## Requirements

1. Three versions by distance, limits of `building-standard.json`, simple shapes to walk round, team colour.
2. Each level shows its own look; level 1 as before, level 2 still wears the first model until it has its own.
3. The return is the approved one of T407, from the ruin (0.30) on.
4. `model/level-3-assembled` in the Hub, with pictures and a film of a real match.

## Acceptance checks

- [x] `Economy.Model` failed for level 3 before the import; it and all `Warlords` tests pass after it.
- [x] A unit walks round it; converted, razed and back in a match.
- [x] Imported and tested in the primary checkout.
- [x] In the Hub as review.

## Implementer report

- `BP_GoldMine3`: 14,980 / 7,490 / 2,696 triangles by distance (limit 15,000), 2 materials, 7 simple shapes; 12.4 x 10.3 x
  13.4 m on a plot of 12 m. The scripts of T410 made it without a change; only its numbers are new (`unreal-level-3.json`).
- The match already chose a look by level through the name (`AWarMineSite::Model`, T381; mines are not drawn by
  `WarBuildingLook::ClassOf`). Level 1 is unchanged; level 2 still wears the first model, 1.2 times as large.
- The heap and the shafts of the carts reach 0.9 m over the round plot. Units go round their simple shapes: three Dwarves
  sent through the mine arrive, 6.4 m from its middle at the nearest.
- `L_Match` and `L_Westeros` have gold mines of level 3: they wear it. The pictures show one put there with `warlords.Mine`.
- A dry one looks like a full one, as at level 1. No dust when it falls.
- All 165 `Warlords` tests pass; in the primary checkout, with the assets copied from this worktree, all 153 `Warlords.Game` tests.

Not done: the way of the pieces in Unreal was compared with the approved return by eye at six moments, not corner by corner.

## Review

Self-review by Claude; no independent reviewer ran.
