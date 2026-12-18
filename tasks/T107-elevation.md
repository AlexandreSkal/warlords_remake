---
id: T107
title: Elevation: three heights, slope speed and high-ground shots
status: done
implementer: claude
reviewer: claude
branch: claude/T107-elevation
depends_on: [T106]
area: [simulation, gameplay, art]
scope: [simulation/**, bridge/**, game/**, content/prototype/**]
validation: [unit, manual]
critics: [critic-gameplay, critic-architecture]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-18 (Claude session, refined with the owner in Q1-Q24). Terrain height matters and is visible.

## Requirements

1. Three heights per cell (low, middle, high), joined by ramps, drawn so the
   difference is visible.
2. Speed x0.8 uphill and x1.2 downhill.
3. Ranged attacks from a higher cell deal x1.2 to a lower target.
4. All values editable in the high-ground and slope mechanics.

## Acceptance checks

- [x] Test: uphill and downhill speeds.
- [x] Test: ranged x1.2 from high to low; melee unchanged.

## Implementer report

Claude, 2026-12-18 (manual session), branch `claude/T107-elevation`.

How it works (`simulation/elevation.hpp`, `nav::Elevation`):

- Each 2-unit cell has a level 0/1/2 (low, middle, high). A ramp is a box of
  cells rising one level along its length toward `up` (+x, -x, +z, -z).
  Height is integer thousandths of a level, linear across a ramp.
- Two cells join where their heights match at both ends of the shared edge;
  otherwise the edge is a cliff. Cliff runs become stadium obstacles
  (`Disc::reach`, unit radius, rounded ends) added to the land obstacles;
  the area flood fill also closes those edges, so a plateau without a ramp
  is refused at once. Fliers ignore cliffs. A 1-cell ramp passes one unit;
  the map's ramps are 2 cells wide.
- Slope speed: per tick, if the next step climbs, speed x uphill, if it
  descends, x downhill (tick-dithered integers, exact average). Across a
  ramp and on the level the speed is unchanged. Fliers ignore it.
- High ground: unit missiles and towers from a cell with higher ground
  (ramp = half level) than the target's deal x1.2, rounded half up; melee
  unchanged unless `ranged-only` is false. Fliers neither give nor take it.
  Spells unchanged.
- Values from `mechanics/slope-speed` and `mechanics/high-ground` through
  `balance.hpp` (`Rules::uphill/downhill/high_ground/high_ground_ranged_only`),
  both now `implemented`.
- Also: buildings need level ground (no ramp, one level); groups line up at
  the click's level (lines and ranks), so they do not stop under a cliff.
- Scene: optional `ground` and `ramps` arrays (world units, even edges),
  validated in `fixture.hpp`.

Map (`make_scene.py`): three hills a side, mirrored for red: A, a middle
plateau over the centre gate (x 28..42, z 8..22) with a high top and a ramp
up to it; B, a middle ridge on the south flank with ramps on both sides; C,
a middle hill with a high top on the north flank. Asserts keep every mine and
temple 4 units off any hill and starts 20 off; no tree was removed. Start
mines unchanged (Hero still reaches all four).

Godot: bridge `grounds()`, `ground_height(x,z)`; `game/terrain.gd` draws tops
(lighter green per level), ramps (tan) and rock walls, 1.2 world units a
level; units, trees, mines, ruins, ghost, grid, flags, dots and rings stand
at the height; clicks march down the view ray to the first raised surface.
Fog and vision unchanged (the veil stays at y=0, slightly offset over hills).

Tests (red first, each confirmed by mutation): `simulation/elevation_test.cpp`
(`make -C simulation elevation`): files to rules; uphill 100 ticks / downhill
67 / flat 80 for 1200 hundredths at speed 15; cliffs refuse walkers, fliers
cross, a walker climbs only via the ramp; ranged 30 -> 36 from above, 30 from
below, on the level and in melee; scene ground parsing and rejections;
buildings on level ground; groups of 6 and 12 stay on the plateau; every
prototype hill reachable from both starts. `game/elevation_test.gd` (in
verify.sh): prototype has codes 1-4, mesh built, units at height, a click on
a plateau lands there. `economy_test.gd` converts the new rows to ints.

Checks: `make -C simulation test` pass; `game/verify.sh` pass ("Simulation
and desktop checks passed"); Hub `npm test` 151/151;
`node hub/server/schema/cli.js` 0 errors.

Performance (crowd test, peak tick): before field 1.65-1.71 ms, gate battle
4.88-5.08 ms; after field 1.68-2.13, gate battle 4.92-5.04 ms. Prototype AI
match, 6000 ticks: mean 0.032 ms with hills vs 0.032 without (68 cliff runs).

Gaps: minimap does not shade heights; fog veil offset over hills; a recruit
may spawn below the cliff of a building at a plateau edge; mines and temples
cannot sit across levels by convention only (generator asserts, loader does
not check); hills do not block sight.

## Review

Claude coordinator review: simulation tests and game/verify.sh rerun on pc-gamer, green. Merged. No independent reviewer ran.
