---
id: T112
title: Find and fix why only two towers can be built
status: done
implementer: claude
reviewer: claude
branch: claude/T112-tower-limit
depends_on: []
area: [gameplay]
scope: [simulation/**, bridge/**, game/**]
validation: [unit, manual]
critics: [critic-gameplay, critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-18 (Claude session). The owner cannot build a third tower; every game stops at two.

## Context

- No tower cap was found in `simulation/world.hpp`. Tower price is 350 gold +
  250 crystal (`human_buildings.hpp`); a match starts with 300 of each.

## Requirements

1. Reproduce in a test (sim and Godot, click and key) what blocks the third tower.
2. Fix the cause. If it is a real rule (price, placement, cap), the game must say
   why the order is refused instead of doing nothing.
3. Check other buildings for the same block.

## Acceptance checks

- [x] A test builds three or more towers with enough resources.
- [x] A refused build shows its reason in the UI.

## Implementer report

Claude, 2026-12-18, branch `claude/T112-tower-limit`, commits `32cb666`
(simulation) and `ec80413` (bridge, game, README).

Root cause. There is no tower cap anywhere (simulation, bridge or panel).
Reproduced on the real scene (trees, hills, fog) in C++ and Godot: a Peasant,
the Hero, or both selected, by F9/Tab F1 and by the button, build five towers
in a row when they can pay. In a normal match the third tower is stopped by
legitimate rules that the game reported badly:

1. Gold. A tower is 350 gold + 250 stone (stone, not crystal), 3.5 Barracks.
   The match starts with 300 gold and the one start gold mine pays 2 gold/s
   (4/s with 8 Peasants). Played out (convert, Palace, towers as soon as
   affordable) towers come at 70 s, 245 s and 420 s: about 175 s of all gold
   income per tower, before any recruits. Within a 5-7 minute game (red
   attacks at 60 s) two towers is the practical maximum. Not changed: it is
   balance (WBC2 price), for the owner to decide.
2. Placement. Every click-time refusal printed the same "Site blocked ·
   Choose open ground", whatever the rule: at the start only a circle of about
   ten units around the base is explored ("Explore this ground first"), and
   it holds four mines, trees, the units and the builder beside its last site.
3. A real bug: `can_build` (the green ghost) skipped the builder's path
   check that `place` did on the click, so level ground the builder cannot
   reach (a plateau without a ramp, a closed-in cell) showed green and the
   click failed with the generic message.

Fix:
- `World::build_refusal(builder, kind, x, z)` returns why a site is refused,
  "" when allowed; `can_build` is "no refusal", and it now includes the path
  check, so ghost and click always agree. Same rules for every kind (Palace,
  buildings, tower, wall). Bridge `build_refusal`.
- Game: a red ghost puts its reason on the status line, a green one the
  placement hint; a refused click (Shift or not) and a wall line with no
  section say the reason; placement stays on. Messages: "Not enough gold and
  stone", "Requires Palace Lv 2", "Too close to the map edge", "Explore this
  ground first", "Ground must be level", "Cell occupied", "Units stand in the
  way", "Trees in the way", "A mine is in the way", "No way to reach the
  site", each followed by "· Choose another spot". The F-key/button check
  before placing keeps "Need 350 gold and 250 stone".

Tests (red first):
- `simulation/grid_test.cpp` `refusals`: each reason; for tower, Palace,
  Barracks and wall a level plateau without a ramp is refused with no
  payment (failed before the fix: refusal "" while `build` failed).
- `simulation/tower_test.cpp` `many_towers`: a Peasant builds four towers,
  the Hero a fifth (passed before the fix: no cap in the simulation).
- `game/economy_test.gd` `exercise_many_towers`, key and click passes: four
  towers by F9/button and click, advancing the simulation, all finished;
  ghost red with "Cell occupied · Choose another spot" on a tower, hint back on
  free ground; click on a tower, on a mine, then without gold; Barracks (F2)
  and Wall (Tab, F2) on a mine. Failed before the UI change on the status text.

Checks: `make -C simulation test` passed; `game/verify.sh`: "Simulation and
desktop checks passed". `build_refusal` costs 0.05 ms on average (worst
0.25 ms) on the real map, so the ghost calls it every frame.

Critic checklists (gameplay, UI): no balance value changed; the tower price
and gold income are reported above for the owner. Messages are short and fit
the clipped status line at 960x540. Nit left: the pre-placement check says
"Need 350 gold and 250 stone", the click-time one "Not enough gold and stone".

## Review

Claude coordinator review: simulation tests and game/verify.sh rerun on pc-gamer, green. Merged. No independent reviewer ran. No tower cap existed: gold income limits towers; refusals now name the reason.
