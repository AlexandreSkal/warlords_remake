---
id: T463
title: Crystal Mine, level 2, in the Unreal game with its return
status: in-progress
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
waiting_on:
owner_action:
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

- [ ] `Economy.Model` failed for level 2 before the import and passes after it.
- [ ] Units walk round it; converted, razed and back in a match.
- [ ] In the primary checkout too, built and tested there.
- [ ] In the Hub as review.

## Implementer report

## Review

Self-review by Claude; no independent reviewer ran.
