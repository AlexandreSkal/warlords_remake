---
id: T106
title: Map grid: buildings and trees occupy cells
status: done
implementer: claude
reviewer: claude
branch: claude/T106-map-grid
depends_on: [T104, T105]
area: [simulation, gameplay]
scope: [simulation/**, bridge/**, game/**, content/prototype/**]
validation: [unit, manual]
critics: [critic-architecture, critic-gameplay]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-18 (Claude session, refined with the owner in Q1-Q24). Players can wall a base with buildings and trees: what fills a cell blocks
it, and a one-cell gap lets exactly one unit through.

## Context

- Movement is continuous with disc obstacles (`simulation/navigation.hpp`);
  groups of 400 and formations must keep working.

## Requirements

1. A grid over the map. Buildings, mines, temples and trees occupy cells;
   footprints are editable in Balance (Palace 2x2, tower 1x1, mine 2x2).
2. Placement snaps to cells. Pathfinding treats occupied cells as walls.
3. Units move freely between free cells; a one-cell gap passes one unit.
4. Optional grid overlay while placing buildings.

## Acceptance checks

- [x] Test: a Palace next to a tree leaves no path between them.
- [x] Test: a one-cell gap lets units through one at a time.
- [x] Crowd and formation tests still pass.

## Implementer report

Claude, 2026-12-18 (manual session), branch `claude/T106-map-grid`.

Cell size: `nav::cell` = 200 hundredths (2 world units), edges on multiples
of 200, so the 216x216 map is 108x108 cells. Unit radius is 55: a one-cell
gap leaves a 90-wide lane for centres, one unit; two units side by side need
110. A static_assert keeps the cell between 110 and 220.

Changes:

- `navigation.hpp`: obstacles may be squares (`Disc::square`): the filled
  cells grown by the unit radius with rounded corners (sharp corners made
  units clip and oscillate at tangents). `snap`, `block`, integer segment
  tests. Free cells are labelled into areas by a 4-connected flood fill,
  cached per set of grid obstacles; `route` refuses a goal in another area
  or inside an obstacle at once (this kept failed 100k-node searches out of
  the fixture growth run). The gate lane finder skips gaps whose middle is
  filled.
- `catalog.hpp`, `balance.hpp`, `content/mechanics/building-grid.json`
  (status implemented): footprints per kind, read from `<kind>-size`,
  `temple-size`, `mine-size` (1..5 cells). Palace, barracks, smithy, archery
  range, stables, market, eyrie, cathedral, library, temples and mines 2x2;
  tower and wall 1x1.
- `world.hpp`: buildings, temples, mines and trees block their cells;
  placement snaps (odd sizes on a cell centre, even on a corner) with `site`;
  `can_build` tests square overlap; builders, miners and attackers stand
  beside the square; walls take every cell of the line; a unit whose goal
  gets built over stops; a unit pressed against a cell corner searches round
  it to its next waypoint. Dead `body`, `palace_body`, `wall_step` removed.
- `make_scene.py`/`scene.json`: mines and trees on the grid; start mines
  gold (-6,0), stone (2,-4), metal (0,6), crystal (6,4) so none touch (the
  Hero still reaches the farthest, 7.28 away, within 8); old groves thinned
  so no two trees touch, else they fenced bases.
- Bridge `site`, `cell`, `cells`; Godot ghost is a square on the snapped
  site with a cell overlay while placing; mines pick over their footprint.
- Tests: new `grid_test` (snap, wall cells, Palace by a tree has no path,
  six units through a one-cell gap one at a time, lane width), plus geometry
  updates in existing C++ and Godot tests; economy_test checks the ghost
  snap and overlay. Building click and key coverage kept.

Checks: `make -C simulation test` pass; `game/verify.sh` pass; Hub
`npm test` 151/151; `node hub/server/schema/cli.js` 0 errors.

Performance (crowd gate battle peak tick, 3 runs each): main 4.40-4.53 ms,
branch 4.85-4.91 ms (+10%); field 1.64-2.00 vs 1.65-1.85 ms. The gate battle
now ends at tick 5472 with 10 survivors (was 6819, 3); the diagonal gate is
one cell wide and single file (2162 ticks).

Gaps: units larger than one cell (2x2) are future work; mine and temple
models are not rescaled to their squares; the overlay always shows while
placing (no toggle); the units-per-cell parameter is descriptive only.

## Review

Claude coordinator review: simulation tests and game/verify.sh rerun on pc-gamer, green. Merged. No independent reviewer ran. Gate battle peak tick about 10% slower (4.9 ms).
