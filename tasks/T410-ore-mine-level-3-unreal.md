---
id: T410
title: Ore Mine, level 3, in the Unreal game with its return
status: in-progress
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
waiting_on:
owner_action:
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
- [ ] `Economy.Model` and all `Warlords` tests pass.
- [ ] A unit walks round it; converted, razed and back in a match.
- [ ] Imported and tested in the primary checkout.
- [ ] In the Hub as review.

## Implementer report

## Review
