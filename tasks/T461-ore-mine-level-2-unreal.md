---
id: T461
title: Ore Mine, level 2, in the Unreal game with its return
status: review
implementer: claude
reviewer: claude
branch: claude/T461-ore-mine-level-2-unreal
depends_on: [T381, T410, T420, T446, T454]
area: [art, gameplay]
scope: [unreal/**, art/models/common/ore-mine/**, content/art/common/ore-mine/**, tasks/T461-ore-mine-level-2-unreal.md, tasks/T454-ore-mine-level-2-return.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve model/level-2-assembled (VA01) of the Ore Mine in the Hub, or ask for changes.
---

## Goal

Owner request from the Hub Flow (2026-12-26): step `game` of `common/ore-mine`, level 2. An ore mine of level 2 in the
match wears its own model, takes the colour of its owner, and when razed lies in ruins and comes back by itself.

## Requirements

1. Three versions by distance, limits of `building-standard.json`, simple shapes to walk round, team colour.
2. Each level shows its own look; levels 1 and 3 as before.
3. The return is the approved one of T454, from the ruin (0.30) on.
4. The flames burn over the chimney and in both low hoods; a dry mine is cold.
5. `model/level-2-assembled` in the Hub, with pictures and a film of a real match.

## Acceptance checks

- [x] `Economy.Model` failed for level 2 before the import and passes after it.
- [x] Units walk round it; converted, razed and back in a match.
- [x] In the primary checkout too (the imported assets copied from this worktree), built and tested there.
- [x] In the Hub as review.

## Implementer report

- `BP_OreMine2`: 12,217 / 6,108 / 2,199 triangles by distance (limit 15,000), 2 materials, 8 simple shapes; 11.7 x 7.6 x
  5.5 m on a plot of 12 m in the export, 0.625 of that in a match (T420).
- The match already chose a look by level through the name (`AWarMineSite::Model`, T381; mines are not drawn by
  `WarBuildingLook::ClassOf`), so no game code changed. The assets of levels 1 and 3 were not touched.
- Table of places against `coming_back_level_2.py`, 51 moments: nothing shows early or late; over the ground a corner is at
  most 11 cm off, in flight. Under the ground some drift more, where nobody sees it.
- In a match three Dwarves sent through it arrive, 4.1 m from its middle at the nearest (its plot reaches 3.75 m).
- The flames burn over the chimney and in both hoods, and go out with the glow when the mine is dry.
- `check_mine.py`: the blue company razed the red mine before its picture, and the dry one was then gone; now it leaves first.
- The rule "a level without a model shows the first one" is now tested with the Quarry, whose level 2 has none yet.
- `L_Match` has ore mines of level 2: they wear it. The pictures show one put there with `warlords.Mine`.
- No dust when it falls.

## Validation results

`Economy.Model` failed first ("level 2 of the Ore Mine has its own") and passes with the model. In the worktree all 157
`Warlords.Game` tests that ran pass; `Hud.Screen.Upgrade` was not run (over 20 GB of memory, T444).
In the primary checkout, after the merge, 156 of the same 157: `Base.StepAside.Lane` was marked failed only by an engine error
in the log, two engines moving the same `CachedAssetRegistry` file at once; it passed three times when repeated. The mine was
also seen there in a match: units walk round it, blue, dry and cold.

## Review

Self-review by Claude; no independent reviewer ran.
