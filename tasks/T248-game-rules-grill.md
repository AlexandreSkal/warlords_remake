---
id: T248
title: Agree the game rules with the owner before building the game in Unreal
status: in-progress
implementer: claude
reviewer: claude
branch: main
depends_on: []
area: [gameplay, docs]
scope: [tasks/T248-game-rules-grill.md]
validation: [manual]
critics: [critic-gameplay]
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Answer the questions of the current round in the chat
---

## Goal

Owner, 2026-12-24: start the working of the game itself in Unreal, which today
only moves units. The owner sent eight older design documents (overview,
economy, terrain and attacks, forest, day/night/rain, grid, balance, future
ideas; number 07, art direction, was not sent) and asked for a Grill Me round,
because they differ from decisions taken since. No code before the owner
confirms the result.

## Where the documents differ from the project

| Topic | Documents | Project today |
|---|---|---|
| Forest | Any unit walks in, slower; hides, ambush | Units stop at the edge (T178); backlog T108: by unit size |
| Mine workers | Room for 4, 6, 8 by level | 8 at every level |
| Dry mine | Workers never come back | Workers walk out again |
| Dry income | Much lower than normal | 0.5/s, the same as a level 1 mine |
| High ground | Range and damage, bonus and penalty | Damage x1.2 from above only |
| Slopes | Differ by unit group | x0.8 and x1.2 for all |
| Cliffs | Block sight from below | Sight ignores height |
| Day and night | Equal length | 8 and 4 minutes |
| Rain | One of three states | Does not exist; its race values are stored |
| Look | Dark, near Path of Exile 2 | War for Westeros (T230) |

Already the same: four resources without wood, automatic income, four level 3
mines at the start, workers spent for good and lost on conversion or razing,
a razed mine comes back neutral unless dry, a building grid, no effect of the
time of day except by race.

The rules run in `simulation/` (Humans only). Unreal does not use it: its units
move by the engine's nav mesh (T170). Art ready for the game is Dwarf only.

## Decisions

Round 1 (owner, 2026-12-24):

1. Where a document and a later decision differ, the later decision stands.
2. The game logic is written again inside Unreal, not linked from
   `simulation/`: the project is young, so take what is best in the long run.
   `simulation/` and its tests are the reference for the rules until then.
3. First playable race: Dwarves, on both sides. A building without art is a
   plain block.
4. Woods block every unit, as in Unreal today. Entering, stealth and ambush are
   backlog (T249).
5. Eight workers in a mine of any level.
6. Workers make a mine run dry sooner.
7. A dry mine keeps its workers and pays 25% of the base rate of its level,
   with nothing extra for workers.
8. Arrows from above: damage +20%, range +1; from below: damage -10%, range -1.
   Direct magic does not change; the catapult changes range only. First values.
9. Slopes: 0.8 up and 1.2 down; cavalry 0.9 and 1.3. First values.
10. Who stands below a cliff does not see its top; fliers and allies on top
    reveal it. Slopes do not block sight.
11. Day and night 6 minutes each, set per map. Rain falls by day or night and
    only touches races with a rule for it; after the first playable version.
12. Scenery stays after War for Westeros; the dark tone is for creatures and
    daemons. Document 07 may still change this.

## Implementer report

## Review
