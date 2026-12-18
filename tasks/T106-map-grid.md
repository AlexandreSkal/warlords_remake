---
id: T106
title: Map grid: buildings and trees occupy cells
status: todo
implementer: claude
reviewer: claude
branch: claude/T106-map-grid
depends_on: [T104, T105]
area: [simulation, gameplay]
scope: [simulation/**, bridge/**, game/**, content/prototype/**]
validation: [unit, manual]
critics: [critic-architecture, critic-gameplay]
max_attempts: 2
attempts: 0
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

- [ ] Test: a Palace next to a tree leaves no path between them.
- [ ] Test: a one-cell gap lets units through one at a time.
- [ ] Crowd and formation tests still pass.

## Implementer report

## Review
