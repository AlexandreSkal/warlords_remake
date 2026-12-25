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

Round 2 (owner, 2026-12-24). Answered: 19, 23, 24; the others were recommended
and not objected to, so they stand until the owner says otherwise.

13. Online play comes later. Start with one player against the AI, but every
    order goes through the server side of Unreal's own network model. Measure
    the traffic of hundreds of units early.
14. Rules in Unreal C++ with automated tests, Blueprint only for looks, values
    in `content/`, edited in the Hub.
15. First playable: Dwarves against Dwarves on one map: convert mines, staff
    them, build Citadel and Armory, train, fight, beat a simple AI.
16. A side starts with a Hero, one Dwarven Smith and 300 of each resource,
    without a base. The Hero uses the Dwarf Lord's model for now.
17. Times are the real WBC2 seconds, with one general speed setting.
18. Heroes, generals (Dwarf Lord) and the Citadel convert; one order takes every
    mine in the radius. The Citadel is slower and reaches farther.
19. Taking damage stops a conversion. The Hero's Conversion skill makes it
    faster. Every converter has its own progress: whoever reaches 100% takes the
    mine, and a rival still converting takes it from them on reaching 100%, so
    the last to finish holds it.
20. A razed mine pays 75, 150 or 300 by level, loses twice that from its stock and
    comes back neutral after 4 minutes, same level. A side may raze its own.
21. There is an army limit, by the WBC2 formula with larger numbers, aiming at
    100 a player. Workers inside a mine do not count.
22. Stored resources are capped: 1000 and 500 more per base level.
23. A dead Hero does not come back in that match.
24. Victory follows WBC2's own rule (T250 finds it).

## Round 3 (owner, 2026-12-24)

"Yes to all the others": each line below stands as written, except 28, 32 and
34. 28: three towers at the start is the normal case, unless the map has a rule
that takes them away. 32: still open, the owner did not understand the question.
34: walking speed must match the Speed value; keep WBC2's 3.3 m/s at Speed 4 and
its proportion for every other value.

- 25: a Smith takes two of the eight places of a mine.
- 26: stock limit 1000 at Citadel level 1, 500 more per level, up to 3000.
- 27: army limit is the WBC2 formula doubled (about 110).
- 28: three finished towers near each start, unless the map takes them away
  (this changes item 16).
- 29: Dwarves lose 10% of speed uphill, others 20%.
- 30: WBC2 sight distances (4, 7, 10, 13, 16 and 19 cells).
- 31: sight by building, growing with the Citadel.
- 32: (answered in round 4) no limit to how many units are selected at once.
- 33: attack-move, which WBC2 lacks.
- 34: the WBC2 table of Speed with 2 m a cell: 3.3, 4.7 and 6.9 m/s at Speed 4,
  10 and 20.
- 35: the Foundry is in the first version (it trains the Smith).
- 36: WBC2 footprints with a 2 m cell for now.
- 37: paid repair as in WBC2 (90 s, or 45 s at double price).
- 38: the Hero stays at level 1 in the first version; a lasting hero later.
- 39: work queued in an unfinished building is paid at once (T113); WBC2 charges
  when the work starts.
- 40: the RuneLord uses Doomstones by himself.
- 41: keys Z hold, X stop, J attitudes, Delete drops the last of the queue.
- 42: five game speeds from 0.5 to 2.

## Round 4 (owner, 2026-12-25)

"Yes to all", to these as they were put to the owner:

- 32: no limit to how many units are selected at once.
- 43: the same metres a second in every direction (WBC2 is 41% faster on
  diagonals).
- 44: an unfinished building without a builder inside does not keep a side
  alive.
- 45: resources can be traded as in WBC2, by the player and the computer: 100 of
  one resource become 50 of another. The owner was told this needs the Trade
  research; in WBC2 Dwarves trade at the Trading Post without it (program
  0x4c98f0). Built like WBC2 (T326), and the owner is told.
- Animation: the Runner's sprint clip may serve the other Dwarves, because the
  jog plays too fast at WBC2's speeds (T324).
- 46: next are idle units that step aside in narrow lanes (T325) and the fog of
  war (T327).

## Scope change

Owner, 2026-12-24: take WBC2 apart mechanic by mechanic (play it if needed),
build each one in Unreal, and reach a playable match of Dwarves against Dwarves
with light stand-in models for missing bases. Parallel agents. A WBC2 rule that
differs from a decision above goes back to the owner as a question. The Hub gets
a canvas of all mechanics by segment, showing which are WBC2's, changed, our
own or unused.

- T250: study WBC2 by segment into `content/mechanics-map/`.
- T251: the canvas in the Hub.
- T252: the base of the game in Unreal; the mechanics follow, one task each.

## Implementer report

## Review
