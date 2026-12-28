---
id: T591
title: Walls drawn aslant
status: review
implementer: claude
reviewer: codex
branch: claude/T591-diagonal-walls
depends_on: [T578]
area: [gameplay, docs]
scope: [unreal/WarlordsSpike/Source/**, content/mechanics-map/construction.json, tasks/T591-diagonal-walls.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Draw a wall with Shift and press R until it goes aslant; send a crossbow up on it
---

## Goal

A line of walls can go aslant (owner, 2026-12-27: "se possivel trabalhe na opcao diagonal tambem"). The owner also
accepted the price of the wooden gate of T578: 80 gold, 30 s, 300 hits.

## Requirements

1. Two pieces of a wall that meet only at a corner are one wall, unless a third joins them round that corner. A piece between
   two in a straight line aslant is a section, turned by 45 degrees and longer.
2. R changes the way of a line: two with a square corner, two with a part aslant. With Shift the next part keeps it.
3. Shooters stand on it, an army breaks through it, the places are drawn on it as on any other wall.
4. No gate aslant.

## Acceptance checks

- [x] Tests: shape, line, places, breach; R by key on the screen.
- [x] Tests of the match pass.

## Implementer report

- `UWarWalls::Beside`, `ShapeOf`, `Runs`, `Line` (`Bends`); `WarBuildingLook::Lay` turns what blocks the way;
  `UWarBuilding::EdgeFrom` measures to the turned section, so reach and the way to it fit what is seen.
- The tests were written before the code but not run against the old code: it has not these names.
- A piece aslant costs the same and covers 2.8 m in place of 2: a wall aslant is 41% longer for its price. For the owner
  to say if that is too much.

## Review

Self-review by Claude; no independent reviewer ran.
