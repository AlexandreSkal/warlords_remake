---
id: T466
title: Quarry, level 2, in the Unreal game with its return
status: in_progress
implementer: claude
reviewer: claude
branch: claude/T466-quarry-level-2-unreal
depends_on: [T386, T425, T420, T448, T455]
area: [art, gameplay]
scope: [unreal/**, art/models/common/quarry/**, content/art/common/quarry/**, tasks/T466-quarry-level-2-unreal.md, tasks/T455-quarry-level-2-return.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve model/level-2-assembled (VA01) of the Quarry in the Hub, or ask for changes.
---

## Goal

Owner request from the Hub Flow (2026-12-26): step `game` of `common/quarry`, level 2. A quarry of level 2 in the match
wears its own model, takes the colour of its owner, and when razed lies in ruins and comes back by itself.

## Requirements

1. Three versions by distance, limits of `building-standard.json`, simple shapes to walk round, team colour.
2. Each level shows its own look; levels 1 and 3 as before.
3. The return is the approved one of T455, from the ruin (0.30) on.
4. `model/level-2-assembled` in the Hub, with pictures and a film of a real match.

## Acceptance checks

- [x] `Economy.Model` failed for level 2 before the import and passes after it.
- [ ] Units walk round it; converted, razed and back in a match.
- [ ] In the primary checkout too, built and tested there.
- [ ] In the Hub as review.
