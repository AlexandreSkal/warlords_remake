---
id: T425
title: Quarry, level 3, in the Unreal game with its return
status: review
implementer: claude
reviewer: claude
branch: claude/T425-quarry-level-3-unreal
depends_on: [T386, T405, T409, T410]
area: [art, gameplay]
scope: [unreal/**, art/models/common/quarry/**, content/art/common/quarry/**, tasks/T425-quarry-level-3-unreal.md, tasks/T409-quarry-level-3-return.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve model/level-3-assembled (VA01) of the Quarry in the Hub, or ask for changes.
---

## Goal

Owner request from the Hub Flow (2026-12-25): step `game` of `common/quarry`, level 3. A quarry of level 3 in the match
wears its own model, takes the colour of its owner, and when razed lies in ruins and comes back by itself.

## Requirements

1. Three versions by distance, limits of `building-standard.json`, simple shapes to walk round, team colour.
2. Each level shows its own look; level 1 as before, level 2 still wears the first model until it has its own.
3. The return is the approved one of T409, from the ruin (0.30) on.
4. `model/level-3-assembled` in the Hub, with pictures and a film of a real match.

## Acceptance checks

- [x] `Economy.Model` failed for level 3 before the import; it and all `Warlords` tests pass after it.
- [x] A unit walks round it; converted, razed and back in a match.
- [x] Imported and tested in the primary checkout.
- [x] In the Hub as review.

## Implementer report

- `BP_Quarry3`: 13,691 / 6,845 / 2,464 triangles by distance (limit 15,000), 2 materials, 9 simple shapes; 10.6 x 9.3 x
  5.1 m, inside its plot of 12 m. The scripts of T410 made it without a change; only its numbers are new
  (`unreal-level-3.json`). Its table of places is 8,330 columns wide.
- The match already chose a look by level through the name (`AWarMineSite::Model`, T381; mines are not drawn by
  `WarBuildingLook::ClassOf`). Level 1 is unchanged; level 2 still wears the first model, 1.2 times as large.
- Three Dwarves sent through it walk round it and arrive, 6.3 m from its middle at the nearest.
- Razed it is a ruin at once and comes back in the last 60 of its 240 seconds, as at level 1.
- `L_Match` has quarries of level 3: they wear it. The pictures show one put there with `warlords.Mine`.
- In a match the sign on the boulder stands edge on to the camera; its colour is not seen from there. The rims of the
  carts and the two front signs show the owner.
- A dry one looks like a full one, as at level 1. No dust when it falls.
- All 165 `Warlords` tests pass in the worktree. In the primary checkout, with the assets copied from it, all 154
  `Warlords.Game` tests pass. `Buildings.Opening` failed once there: another run was testing the same checkout and both
  wrote the asset cache of the editor (`CachedAssetRegistry`); it passes when it runs alone.

Not done: the way of the pieces in Unreal was compared with the approved return by eye at six moments, not corner by corner.

## Review

Self-review by Claude; no independent reviewer ran.
