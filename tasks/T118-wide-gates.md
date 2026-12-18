---
id: T118
title: Four-cell gates that turn with the wall, AoE2 style
status: done
implementer: claude
reviewer: claude
branch: claude/T118-wide-gates
depends_on: [T114]
area: [gameplay, simulation]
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

Owner, 2026-12-18 (Claude session, refined in Q1-Q18). A one-cell gate
lets too few units through. Gates become 4 cells long and 1 deep, like Age
of Empires, and replace the T114 one-cell gate.

## Context

- T114: `content/mechanics/gate.json`, `gate-size` in
  `content/mechanics/building-grid.json`, `simulation/gate_test.cpp`,
  gate rows in `simulation/human_buildings.hpp`.
- The T106 grid only knows square footprints; a gate needs a rectangle
  (4x1 or 1x4).

## Requirements

1. Grid footprints may be rectangles with an orientation (horizontal or
   vertical). The gate is `gate-length` 4 by 1 cell, from content.
2. Placed over own wall: the ghost snaps to the wall direction and replaces
   4 straight wall cells (no refund). On free ground, R turns it.
3. The whole gate opens when an own unit comes near: all 4 cells pass, so
   several units cross side by side. Enemies treat it as wall and attack it;
   destroyed, it leaves a 4-cell gap. Lock and unlock as in T114 (key
   chosen by T120; keep the current key until then).
4. Price 80 gold, 160 stone, 50 s of work, editable in `gate.json`.
5. The one-cell gate is removed.
6. Click and key coverage in `game/economy_test.gd` (AGENTS.md rule).

## Acceptance checks

- [x] Test: a 4-cell gate placed over a straight wall replaces 4 wall cells
      in the wall's direction; a bend refuses it with a reason.
- [x] Test: 4 own units cross a walled line side by side faster than through
      one cell; enemies cannot cross.
- [x] Test: R turns the ghost on free ground.
- [x] `make -C simulation test` and `game/verify.sh` pass.

## Implementer report

Claude, 2026-12-18, branch `claude/T118-wide-gates`, commits `6f24185`
(simulation, content) and `a708a97` (bridge, game, README).

How it works:
- Footprints are `World::Box` (center, half sides along x and z). `Rules`
  gains `lengths` (`{"gate",4}`) and `length(kind)`; a kind without a length
  is square, so every other building keeps its footprint, snapping, reach,
  range and obstacles exactly as before. A long box is made of one-cell
  squares (`squares()`): obstacles (so the area flood fill and `on_grid` are
  unchanged), reach for conversion, attack range (`within()`), and attackers
  leave all its squares out of their route (`leave_out()`; before, they would
  find no route to a gate's center). `Entity::turned` says a long footprint
  runs along z; snapshots and memories carry it.
- Content: `gate-size` became `gate-length` (4) in building-grid; the gate
  is one cell deep (fixed). mechanics/gate: 80 gold, 160 stone,
  50 build-seconds (133 ticks, same semantics); the compiled row matches.
  Summary and notes updated in both files. `node hub/server/schema/cli.js`:
  0 errors (the one existing warning on prototype/scene.json).
- Placement: `build`, `build_refusal`, `can_build`, `queue_build`, `place`,
  `site` and `fits` take `turned`. `facing(kind,x,z,asked)` decides: over a
  section of the builder's own wall the gate takes the wall's direction
  (sections beside it along x or z); elsewhere, or where sections meet both
  ways, as asked. A gate that would replace a section with an own wall beside
  it across the gate is refused: "Gate must run along a straight wall"
  (bend, crossing, thick wall). Sections under it are removed, no refund.
- Passage: unchanged rule, now for all 4 cells: open to its side when
  finished and not shut; a wall for enemies; destroyed leaves 4 free cells.
  `gate_state` "open" when an own unit is within a cell of the box.
- Godot: while placing a gate the ghost is 8x2 world units (4x1 cells),
  turned by R or the new " R  Turn gate " button in the tactics row (shown
  only while placing a long building); over an own wall the ghost follows
  `facing()`. Lock/unlock keeps F1. Bridge: `facing()`, catalog `length`,
  `turned` on build/can_build/build_refusal/site/queue_build (default false),
  `gates()` direction from `turned` (no more neighbour guessing). The gate
  model spans four cells (posts at ends and middle, one long door and bar).

Tests (red first):
- `simulation/gate_test.cpp` rewritten: failed first to compile (`facing`
  missing), then green. Covers: enemy has no route at any of the 4 cells;
  four Knights abreast cross the gated row in fewer ticks than through a
  one-cell gap; unfinished gate blocks its owner; lock/unlock with a unit
  inside; enemy strikes from beside the end cell and, destroyed, the 4 cells
  are free; an enemy from afar walks up and destroys it (failed with
  `!look(far,50)` before `leave_out`); gate over a wall along x and along z
  turns with it whatever was asked and replaces 4 sections, paid once; an L
  refuses with the reason; enemy wall and tower "Cell occupied"; turned on
  free ground fills 4 cells along z; built-in price 80/160/133 ticks;
  determinism.
- `simulation/balance_test.cpp`: gate is 1 deep and gate-length long,
  price/time from content (failed first: `Rules::length` missing).
- `game/economy_test.gd` `exercise_gate`, key and mouse passes: 8 wall
  sections in a tree row; Peasant and Hero each place a gate; ghost 8x2 on
  free ground, R key (or the Turn gate button by click) makes it 2x8, over the
  wall it is 8x2 again, centred on the wall, green; 4 sections removed; then
  the T114 lock/pass checks; finally the Hero places a turned gate on free
  ground (gates() reports along z). Failed first at the ghost scale assert
  (`(2.0, 1.0, 2.0)`, line 845).

Checks: `make -C simulation test` pass (26 targets; battle peak tick
5.29 ms, in T114's range); `game/verify.sh`: "Simulation and desktop checks
passed".

Gaps:
- Scene JSON cannot place a turned gate (no `turned` field in fixtures);
  scripted gates run along x.
- A gate may lie partly on free ground and partly on wall (only bends,
  crossings and thick walls refuse), so it can stick out past a wall's end;
  nothing slides it to fit the wall.
- The gate keeps one wall section's hits and armor (600, compiled) for 4
  cells; worth a balance look.
- Gate depth is fixed at 1; only the length is content.
- Selection radius of the gate model is 2 world units around its centre, so
  clicking near an end may miss it.
- Red AI still neither builds gates nor breaches walls on purpose.

## Review

Claude coordinator review, 2026-12-18: re-ran `make -C simulation test`
(pass, peak tick 5.68 ms) and `game/verify.sh` (pass) in the worktree; read
the report. Gaps accepted for now and reported to the owner (gate keeps one
wall section's 600 hits for 4 cells; selection only near the gate centre; red
AI builds no gates). No independent reviewer ran.
