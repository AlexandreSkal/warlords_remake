---
title: Performance at RTS scale
area: Engineering
order: 3
status: draft
---

## Summary

RTS cost is dominated by a few hot loops over many units: **pathfinding and movement/steering, target acquisition (who is in range), vision/fog of war, and rendering many animated units**. The winning approach is boring: a fixed per-tick CPU budget, data laid out for linear iteration, spatial partitioning for every "nearby" query, amortising expensive work over several ticks, and measuring continuously with a stress scenario. In lockstep, the slowest machine sets the game speed, so sim performance is a multiplayer feature, not polish.

## Good practices

- **Set budgets:** e.g. sim tick at 10 Hz must finish in well under 100 ms on the minimum-spec machine; define a target unit cap (e.g. 8 players x 200 pop) and a benchmark map that hits it.
- **Uniform grid first.** For units of similar size moving every tick, a flat grid (cell size roughly the common query radius) is cheap to update and predictable; quadtrees help with very uneven density; BSP/k-d trees suit static geometry, not moving units.
- **Hierarchical pathfinding:** coarse sector/region graph for long routes, then local navigation. Flow fields shine when many units share a goal (one field per destination instead of one A* per unit); combine with steering/separation for crowds.
- **Amortise:** re-target and re-path on staggered ticks (unit ID mod N), cache paths per group, update fog of war incrementally rather than recomputing it all.
- **Data-oriented layout:** arrays of plain components iterated in order; avoid per-unit heap objects, virtual calls and pointer chasing in hot loops.
- **Keep render separate:** GPU instancing for units, LODs and impostors; the sim must not wait on rendering.
- **Always-on metering:** per-system tick timings visible to testers, and an automated perf test in CI on a stress map that fails on regressions.
- **Determinism constrains optimisation:** multithreading the sim is possible only with deterministic partitioning and merge order; do not use parallel float reductions.

## Lessons from reference games

- **Age of Empires:** 8-player games on a 16 MB P120 thanks to a hand-optimised graphics engine (benchmark went from 7-12 fps to 55 fps); load metering missed AI command bursts. Ensemble also warned that removing metering early let performance problems go unnoticed.
- **Age of Empires II:** five people worked on three pathfinders and two obstruction systems: a high-level router for long distances plus lower-level pathers for crowded groups, fixing AoE1's notorious pathing.
- **Age of Empires IV (GDC 2022):** combines flow fields, hierarchical A* and steering behaviours to handle hundreds of units, different unit sizes and walls that change the map.
- **Supreme Commander 2 / Planetary Annihilation:** tiled flow fields to limit memory and generation time; PA kept the sim at 10 Hz and pushed simulation to dedicated servers.
- **They Are Billions (Numantian):** reported that a stock engine could not move ~400 units smoothly, so they built a custom engine targeting hordes of 20,000-30,000 zombies.

## Common risks

- O(n^2) range checks that pass at 50 units and collapse at 1,000.
- Path requests spiking when a large army is ordered at once (frame hitch for every player in lockstep).
- Garbage-collected languages producing GC pauses in the sim.
- Optimising before the stress map exists; or never building the stress map.
- Heroes/spells with area effects that each scan all units.

## Open questions for Warlords

1. **Target scale:** max units per player and per match (100s like WC3, ~1,000 like AoE2, 10,000+ like They Are Billions)? This drives engine and language choice more than anything else.
2. **Pathfinding approach:** grid A* + steering, hierarchical A*, or flow fields? Tile-based or navmesh terrain?
3. **Min-spec hardware** and whether the web Hub needs to run the sim in a browser (WASM performance).
4. **Language/runtime of the sim:** GC (C#, JS) vs non-GC (Rust, C++) and its effect on tick budget.
5. **Fog of war model** (per-tile visibility counts vs per-unit raycasts) and its cost at the target scale.

## Sources

- [Spatial Partition (Game Programming Patterns, Robert Nystrom)](https://www.gameprogrammingpatterns.com/spatial-partition.html)
- [Pathing in Age of Empires IV: Flow Fields and Steering Behaviors (GDC 2022)](https://www.gdcvault.com/play/1027659)
- [Postmortem: Ensemble's Age of Empires](https://www.gamedeveloper.com/game-platforms/the-game-developer-archives-postmortem-ensemble-s-age-of-empires-)
- [Postmortem: Ensemble Studios' Age of Empires II: Age of Kings](https://gamedeveloper.com/design/postmortem-ensemble-studio-s-age-of-empires-ii-age-of-kings)
- [1500 Archers on a 28.8 (Bettner & Terrano)](https://www.gamedeveloper.com/programming/1500-archers-on-a-28-8-network-programming-in-age-of-empires-and-beyond)
- [Basic flow fields (howtorts)](https://howtorts.github.io/2014/01/04/basic-flow-fields.html)
- [The making of early access hit They Are Billions (GamesBeat)](https://gamesbeat.com/the-making-of-early-access-hit-they-are-billions/)
- [The Tech of Planetary Annihilation: ChronoCam](https://www.forrestthewoods.com/blog/tech_of_planetary_annihilation_chrono_cam/)
- [Data-Oriented Design (Richard Fabian)](https://www.dataorienteddesign.com/dodbook/)
