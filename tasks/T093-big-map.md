---
id: T093
title: Make the map three times wider with mines spread across it
status: done
implementer: claude
reviewer: codex
branch: claude/T093-big-map
depends_on: []
area: [simulation, gameplay]
scope: [simulation/**, bridge/**, game/**, content/prototype/**]
validation: [unit, manual]
critics: [critic-architecture, critic-gameplay, critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-17: the two bases are too close. The map must be 3 to 4 times
bigger, with more mines to convert along the way.

## Context

- Today the map is 72x72 tiles (`nav::limit = 3600` in
  `simulation/navigation.hpp`, 100 world units per tile). `scene.json` has 24
  deposits, the four base mines are level 2 (T082).
- Choice made here: three times the side, 216x216 (`limit` 10800), so the bases
  stand about three times farther apart. If performance allows, 4x (288) is
  also acceptable; record what was measured.

## Requirements

1. Map 216x216. Blue and red start at opposite ends, about three times the
   current distance; each keeps its four level-2 base mines.
2. At least 40 more mines across the map, all four kinds, hidden until
   explored. Level grows toward the middle and away from the bases (1 near,
   3 in contested spots), mirrored so neither side is favoured.
3. Leave four free sites for the Common temples of T094 (marked in scene.json,
   empty for now), spread so each side has two closer and the middle is
   contested.
4. Terrain, trees, gates and obstacles scale with the map, so armies still
   have choke points.
5. Camera limits, minimap, fog grid and pathfinding cover the whole map.
   Red AI scouts and expands to far mines and still attacks the player.
6. Performance: 400 units per side and the full fog at 60 fps on pc-gamer
   (measure with the existing crowd test, scaled).

## Acceptance checks

- Tests that fail first: bases' distance, mine count and symmetry, fog and
  minimap bounds, red reaching a far mine.
- Adjust timing tests (red attack tick, idle defeat) to the new distances.
- `game/verify.sh` passes; check on screen.

## Implementer report

Claude, 2026-12-17 (manual session, no independent reviewer ran).

- Map 216x216, shifted east: x from -54 to 162, z from -108 to 108
  (`nav::west`, `nav::east`, `nav::center_x`, `nav::limit`). Blue keeps its
  base where it was, so the blue-side tests stay valid; red mirrors it through
  (54,0): Palace at (114,3), about 120 units from blue's (3.2x the old 38).
- `content/prototype/make_scene.py` writes `scene.json`: 96 mines (8 base,
  4 level-1 mines about 28 units from each base, 80 on a jittered grid; level
  1 near the bases, 2 farther, 3 in the middle and corners), all mirrored
  with the same kind and level. Four `temple_sites` at (36,±50) and (72,∓50).
  Trees: the old blue-side groves, a wall along x=54 with gates at the
  centre and both flanks (|z|<=10 and 52..64), a few groves, all mirrored.
- Vision, fog texture (216 cells), minimap, camera limits, ground, grass and
  red's scouting grid cover the whole map. Fixture scenes accept
  `temple_sites` (`World::temple_sites()`).
- Red AI: idle troops by the camp muster 15 units in front of it, toward the
  player; without that, recruits blocked the doors of the tree-lined base.
  Build spots reach 16 units. Red now holds a mine more than 30 units away
  in the growth test.
- Timing tests changed for the distance: unattended defeat by 7200 ticks
  (was 5200), red Palace 5 with the attack at 40000 (was 30000), hidden-unit
  search up to 40000 ticks, Godot marches and attacks on red scaled.
- Performance: simulation crowd test peak tick 4.9 ms (gate battle) on
  pc-gamer; `game/verify.sh` runs in seconds. Frame rate with 400 units per
  side on screen was not measured (no display from this session).
- Not checked on screen: Godot screenshots came out blank from this session.

## Review
