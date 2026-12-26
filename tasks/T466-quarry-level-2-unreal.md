---
id: T466
title: Quarry, level 2, in the Unreal game with its return
status: review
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
- [x] Units walk round it; converted, razed and back in a match.
- [x] In the primary checkout too, built and tested there.
- [x] In the Hub as review.

## Implementer report

- `BP_Quarry2`: 13,195 / 6,598 / 2,375 triangles by distance (limit 15,000), 2 materials, 8 simple shapes; 10.1 x 8.2 x
  3.9 m on a plot of 12 m in the export, 0.625 of that in a match (T420). Finished and in ruins it stays inside its plot.
- The match already chose a look by level through the name (`AWarMineSite::Model`, T381; mines are not drawn by
  `WarBuildingLook::ClassOf`), so no game code changed. The assets of levels 1 and 3 were not touched.
- Table of places against `coming_back_level_2.py`, 153 moments: nothing shows early or late, at most 14 cm off, in flight.
- Found on the way: a piece that goes away between two rows of the table slid towards where it comes out again, up to
  1.85 m in at most 0.3 s. `export_mine.py` now keeps it where it left. Mines made before were not exported again.
- In a match three Dwarves sent through it arrive, 4.1 m from its middle at the nearest (its plot reaches 3.75 m).
- The rule "a level without a model shows the first one" has no mine left to show it: the test asks for a level 4.
- `L_Match` has no quarry of level 2: the pictures show one put there with `warlords.Mine`. No dust when it falls.
- A dry one looks like a full one, as at levels 1 and 3.

## Validation results

`Economy.Model` failed first ("level 2 of the Quarry has its own") and passes with the model. In the worktree all 157
`Warlords.Game` tests that ran pass; `Hud.Screen.Upgrade` was not run (over 20 GB of memory, T444).
In the primary checkout, after the merge, with the assets copied from the worktree: the same 157 pass, and in a match units walk
round it and it wears blue.

## Review

Self-review by Claude; no independent reviewer ran.
