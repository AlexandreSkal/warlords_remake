---
id: T410
title: Ore Mine, level 3, in the Unreal game with its return
status: review
implementer: claude
reviewer: claude
branch: claude/T410-ore-mine-level-3-unreal
depends_on: [T381, T395, T398]
area: [art, gameplay]
scope: [unreal/**, art/models/common/ore-mine/**, content/art/common/ore-mine/**, tasks/T410-ore-mine-level-3-unreal.md, tasks/T398-ore-mine-level-3-return.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve model/level-3-assembled (VA01) of the Ore Mine in the Hub, or ask for changes.
---

## Goal

Owner request from the Hub Flow (2026-12-25): step `game` of `common/ore-mine`, level 3. A mine of level 3 in the match
wears its own model, takes the colour of its owner, and when razed lies in ruins and comes back by itself.

## Requirements

1. Three versions by distance, limits of `building-standard.json`, simple shapes to walk round, team colour.
2. Each level shows its own look; level 1 as before, level 2 still wears the first model until it has its own.
3. The return is the approved one of T398, from the ruin (0.30) on.
4. The flames, left out of the models as an effect of the game, burn over the chimney and in both hoods; a dry mine is cold.
5. `model/level-3-assembled` in the Hub, with pictures and a film of a real match.

## Acceptance checks

- [x] `Economy.Model` failed before the change.
- [x] `Economy.Model` and all `Warlords` tests pass.
- [x] A unit walks round it; converted, razed and back in a match.
- [x] In the primary checkout too (the imported assets copied from this worktree), built and tested there with `Warlords.Game`.
- [x] In the Hub as review.

## Implementer report

- `BP_OreMine3`: 14,194 / 7,097 / 2,555 triangles by distance (limit 15,000), 2 materials, 9 simple shapes; 11.8 x 9.0 x
  5.5 m on a plot of 12 m.
- The match already chose a look by level through the name (`AWarMineSite::Model`, T381; mines are not drawn by
  `WarBuildingLook::ClassOf`). Level 1 is unchanged; level 2 still wears the first model, 1.2 times as large.
- Razed it is a ruin at once and comes back in the last 60 of its 240 seconds, as at level 1.
- The flames are ours in Unreal: 9 cards over the chimney and in the hoods. They grow at the end of the return and go out
  when the mine is dry. For that `RTSBuilding` now gives the smoke mesh the progress, and hides it when its fire is out.
- In a match three Dwarves sent through it walk round it (6.4 m from the middle at the nearest) and arrive.
- `L_Match` has metal mines of level 3: they wear the new model. The pictures show one put there with `warlords.Mine`.
- The first pictures had no flames though the test passed: it only asked whether they were shown. Now it asks their size too.
- All 165 `Warlords` tests pass.

Not done: the way of the pieces in Unreal was compared with the approved return by eye at six moments, not corner by corner.
No independent critic ran. No dust or smoke.

## Review
