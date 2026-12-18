---
id: T093
title: Make the map three times wider with mines spread across it
status: todo
implementer: claude
reviewer: codex
branch: claude/T093-big-map
depends_on: []
area: [simulation, gameplay]
scope: [simulation/**, bridge/**, game/**, content/prototype/**]
validation: [unit, manual]
critics: [critic-architecture, critic-gameplay, critic-ui]
max_attempts: 2
attempts: 0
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

## Review
