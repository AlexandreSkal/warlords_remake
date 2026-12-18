---
id: T114
title: Gates in walls: own units pass, enemies do not
status: done
implementer: claude
reviewer: claude
branch: claude/T114-wall-gates
depends_on: [T113]
area: [gameplay]
scope: [simulation/**, bridge/**, game/**, content/mechanics/**]
validation: [unit, manual]
critics: [critic-gameplay, critic-architecture]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-18 (Claude session). Walls exist but have no gates. Like Age of Empires, a gate placed in a wall
lets its owner's units through and blocks enemies.

## Requirements

1. A Gate building that replaces wall cells (or is built in a wall line) and
   fits the T106 grid; footprint and price editable in content.
2. Own units path through it (it opens for them); enemies treat it as a wall
   and can attack it. Optional lock order that closes it to everyone.
3. Peasants and the Hero build it; click and key coverage in economy_test.gd.
4. Drawn open/closed in Godot.

## Acceptance checks

- [x] Test: own units cross a walled line through the gate; enemy units cannot.
- [x] Test: a destroyed gate leaves a gap.

## Implementer report

Claude, 2026-12-18, branch `claude/T114-wall-gates`, commits `f732cf4`
(simulation, content) and `689a5aa` (bridge, game, README).

How gates work:
- `gate` is a building (human_buildings.hpp, wall hits and armor, 600 and
  4/4/4/4/3). Footprint `gate-size` in `content/mechanics/building-grid.json`
  (1 cell, so one unit at a time; gates side by side make a wider way). Price
  and Peasant work in the new `content/mechanics/gate.json` (40 gold, 60
  stone, 30 reference seconds = 80 ticks; guesses, a little above a wall
  section). The loader fills `Rules::prices` / `Rules::build_ticks`; the
  world and the bridge catalog read prices and work through the rules, so the
  buttons show the content values.
- Placement: free cells, or over the builder side's own wall sections, which
  are taken down when the site is placed. **No refund.** Enemy walls and any
  other building stay "Cell occupied"; every other T112 refusal applies as is.
- Passage: `layer_obstacles` takes the passer's side; a finished, not shut
  gate is no obstacle for its own side (routes, group formations, the area
  flood fill, detours, builders). For enemies, and for everyone while under
  construction, it is a wall. Enemies attack it like any building; when it
  dies its cell is free (gap).
- Lock: `lock_gate(id, locked)` (owner only). It shuts once no unit of its
  side touches it, so nobody is shut inside; locked and shut it blocks
  everyone. Conversion by an enemy Hero clears the lock.
- `nav::regions` keeps the last four obstacle sets (was one), as the two
  sides now see different sets.
- Godot: Gate in the build menu (Peasant Tab F3, Hero page 2 F4; Repair moved
  to Tab F4 for Peasants). A selected gate shows Lock gate / Unlock gate on
  F1. Bridge `gates()` gives state (open/closed/locked), wall direction and
  lock; the model turns with its wall, hides the door while own units are
  within a cell of it, and shows an iron bar when locked.

Tests (red first):
- `simulation/gate_test.cpp` (`make -C simulation gates`): own Knight and a
  group of four cross a tree row through the gate, the enemy gets no route
  (failed first on `move_to(1,...)`); unfinished gate blocks its owner; lock
  shuts everyone, a unit inside walks out and then it shuts; a destroyed gate
  leaves a gap the enemy then crosses; Peasant and Hero build gates over own
  wall sections (walls removed, only the gate paid), enemy wall and tower
  refused; price/time from the catalog; two identical runs give identical
  snapshots.
- `simulation/balance_test.cpp`: gate-size, price and time from content,
  build-seconds 0 refused (failed first: gate-size missing).
- `game/economy_test.gd` `exercise_gate`, key and button passes: Peasant
  (Tab, F3) and Hero (its page) place gates by click over wall sections in a
  tree-closed row, green ghost, sections gone, sites finished, gold charged;
  enemy has no route; click the gate, F1 locks (bar shown, no route even for
  own units with both gates locked), F1 unlocks; a Peasant walks through and
  the door hides while it passes. Existing Repair/mixed-page tests updated
  for the new slot.

Checks: `make -C simulation test` pass; `game/verify.sh`: "Simulation and
desktop checks passed"; `node hub/server/schema/cli.js` 0 errors.

Performance (crowd peak tick, 6 runs each, load ~7 from other work): main
field 2.12-2.66 ms, battle 5.34-6.45 ms; branch field 2.17-2.74 ms, battle
5.09-6.56 ms. Same ballpark; the scenes have no gates, so this is the cost of
the passer check and the larger region cache.

Gaps:
- Square footprints only: no 1x2/2x1 gate (the grid has no rectangles yet).
- Hits and armor are compiled like other buildings; only price, time and
  footprint are in content.
- Red AI neither builds gates nor deliberately breaches walls or gates; with
  a closed wall it finds no reachable target (as with walls before).
- Allies do not exist yet: "own side" means same team.
- A unit standing in the doorway keeps a locked gate open (by design, so no
  one is shut in).
- Enemies know where a gate is even under fog, like every other obstacle
  (existing leak, simulation README).

Critic checklists: gameplay (numbers in data, counter = attack the gate,
no pass-through for enemies following own units, no balance value changed
besides the new gate) and architecture (rules in the simulation, view only
reads state; ordered maps, no randomness or clock; the region cache result is
a pure function of its key) found nothing beyond the gaps above.

## Review

Claude coordinator review: simulation tests and game/verify.sh rerun on pc-gamer, green. Merged. No independent reviewer ran.
