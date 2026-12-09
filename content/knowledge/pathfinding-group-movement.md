---
title: Pathfinding and group movement
area: AI and movement
order: 2
status: draft
---

## Summary

Players judge an RTS by how units move more than by almost any other system: units that clump, jam in gates or take odd routes make players babysit them. Modern RTS movement is a **three-layer hybrid**: a coarse high-level graph (sectors/portals or navmesh, searched with hierarchical A*), a **flow field** or per-unit path for local direction, and **steering/collision avoidance** that keeps groups cohesive. Age of Empires IV publicly describes exactly this combination (flow fields + hierarchical A* + steering) for hundreds of units in a world where walls and buildings appear and disappear constantly. Movement is a separate problem from pathfinding and needs its own design and budget.

## Good practices

- **Hierarchy first.** Split the map into sectors (e.g. 10x10 cells) joined by portals; run A* on the portal graph, then build fine data only for the sectors on the route. Cache per-sector flow tiles keyed by exit portal so many paths reuse them.
- **Flow fields for groups to one goal**: cost field -> integration field (Dijkstra/Eikonal wave from goal) -> direction field. One field serves every unit in the group; units can be pushed off-route without repathing. Add a line-of-sight pass near the goal so units walk straight at the end.
- **Per movement class data**: separate cost fields for foot, large, cavalry, flying, naval; inflate walls for large units so they cannot squeeze through narrow gaps.
- **Cost stamps for buildings/walls**: placing a structure stamps costs into the grid, marks sectors dirty and rebuilds on a time-sliced priority queue (fixed ms per tick).
- **Island/connectivity IDs** so unreachable targets are rejected instantly and the cursor can show "cannot go there".
- **Steering layer**: separation, alignment, cohesion, arrival; smooth direction changes across cells; resolve collisions by priority (moving units ask idle ones to step aside); remember avoidance decisions to prevent oscillation.
- **Group rules**: mixed groups move at the slowest member's speed (with a toggle), keep formation shape relative to the leader, and arrive spread around the goal instead of piling onto one point.
- **Determinism**: all movement in the lockstep sim uses fixed tick, deterministic math and stable ordering.
- **Tooling**: in-editor visualisation of cost, portals, flow arrows and per-unit state; designers can paint extra cost.

## Lessons from reference games

- **Supreme Commander 2**: the previous engine used one fixed A* path per unit and stopped units on collision, because repathing on every collision cascaded in large battles; players babysat units. Flow field tiles (sectors, portals, merging A*, cached fields) fixed this and enabled physics pushes on units. Around half or more of the pathable area was "clear" and shared a single default cost tile, saving memory.
- **Age of Empires (Pottinger, 1999)**: treat movement as the other half of pathfinding; keep movement state between updates so units do not undo the previous decision; predict positions; resolve collisions by priority; allow limited overlap rather than strict no-overlap.
- **Age of Empires II**: splitting pathing into a high-level world router plus lower-level crowd routers fixed congestion; automatic formations put strong units in front and kept groups together while travelling. The formation design was simplified from a complex early version to fit real time.
- **Age of Empires IV**: hybrid flow fields + hierarchical A* + steering for fluid, cohesive movement with constant wall/building changes, multiple terrain types and unit sizes.
- **StarCraft II**: per-unit A* paths on a navmesh plus steering, prioritising predictable unit behaviour (per a lead engineer quoted in an academic paper).

## Common risks

- Choosing a technique before deciding unit counts and map scale.
- Clumping at chokepoints and gates; units "dancing" around each other.
- Repath storms when walls go up or many units collide.
- Large units visually clipping terrain or squeezing through gaps.
- Movement CPU cost exploding in big fights; no per-tick budget.
- Non-deterministic floating point breaking lockstep.

## Open questions for Warlords

1. Target unit counts per player and map size? (Drives flow fields vs. per-unit A*.)
2. Which movement classes exist (flying, naval, large monsters, heroes) and can units physically push each other?
3. Can players build walls and gates that block pathing, and can heroes or spells alter terrain (e.g. create obstacles)?
4. Are formations a player-selectable feature or automatic only?
5. Fixed-point or deterministic float simulation, and which engine supports it?
6. Should heroes path with a higher priority (others yield to them)?

## Sources

- [Elijah Emerson, "Crowd Pathfinding and Steering Using Flow Field Tiles", Game AI Pro ch. 23 (Supreme Commander 2)](https://www.gameaipro.com/GameAIPro/GameAIPro_Chapter23_Crowd_Pathfinding_and_Steering_Using_Flow_Field_Tiles.pdf)
- [Frank Cheng, "Pathing in Age of Empires", GDC 2022](https://www.gdcvault.com/play/1027659/Pathing-in-Age-of-Empires)
- [Dave Pottinger, "Coordinated Unit Movement" (Game Developer, 1999)](https://gamedeveloper.com/programming/coordinated-unit-movement)
- [Dave Pottinger, "Implementing Coordinated Movement" (Game Developer, 1999)](https://gamedeveloper.com/programming/implementing-coordinated-movement)
- [Postmortem: Age of Empires II: Age of Kings (Game Developer)](https://gamedeveloper.com/design/postmortem-ensemble-studio-s-age-of-empires-ii-age-of-kings)
- [Red Blob Games, "Flow Field Pathfinding for Tower Defense"](https://www.redblobgames.com/pathfinding/tower-defense/)
- [Red Blob Games blog, "Flow field pathfinding" (2024)](https://redblobgames.com/blog/2024-04-27-flow-field-pathfinding)
- [SBGames 2021 paper citing StarCraft II pathing approach (PDF)](https://www.sbgames.org/proceedings2021/ComputacaoFull/217610.pdf)
- [openage reverse-engineering notes on AoE2 formations](https://simonsan.github.io/openage-webdocs/sphinx/doc/reverse_engineering/game_mechanics/formations.html)
