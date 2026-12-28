---
id: T578
title: Walls drawn as a line, gates and shooters on the walls, in Unreal
status: review
implementer: claude
reviewer: codex
branch: claude/T578-walls-in-unreal
depends_on: [T570]
area: [gameplay, data, docs]
scope: [unreal/WarlordsSpike/Source/**, content/balance/buildings/dwarves.json, content/mechanics/gate.json, content/mechanics/wall-shooters.json, content/mechanics/building-grid.json, content/mechanics-map/construction.json, tasks/T578-walls-in-unreal.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: In a match draw a wall with Shift, put a gate in it and send crossbows up
---

## Goal

The rules of the walls the owner accepted in T570 are played in the Unreal match, with plain shapes.
The 3D models come after this (owner, 2026-12-27: "aprovado, pode seguir com o código primeiro").

## Context

`tasks/T570-walls-and-gate.md` has the accepted rules and sizes. `Game/Buildings/` has placing and building,
`WarGarrison` the units inside a tower, `Combat/` who can strike whom, `RTSUnitMovement` the ways on the nav mesh.

## Requirements

1. Wall pieces lie on one grid of 2x2 cells. A piece between two others in a straight line is a section; every
   end, corner, crossing and neighbour of a gate is the square block.
2. A line: Shift and click sets its start, it follows the mouse, the second click builds it. Each piece is a job of
   its own, paid when its work begins; the builders selected share the line.
3. A gate of 4 cells for each wall, on free ground or over an own straight wall. Only its own side passes.
4. Stone wall: one shooter for every two sections, up through the nearest block, seen on top, where he can be shot
   and not struck by hand. He counts as on high ground. If his section falls he falls with it and loses hits.
5. The places are seen on the walkway while a wall is selected: green free, red taken.
6. An army whose way is closed by a wall breaks it.

## Acceptance checks

- [ ] Tests for each requirement, seen failing first; the new cards by click and by key.
- [x] `build_and_test.sh Warlords.Game` passes; `hub/server/schema/cli.js` passes.
- [x] Pictures from a match.

## Implementer report

- `Game/Buildings/`: `WarWalls` (grid, shapes, lines, gates), `WarWallShooters` (places, climbing, falling), tests in
  `WarWallsTest.cpp`. `UWarCombat::Breach` breaks through; `RTSUnitMovement` says when a way does not reach its end.
  Screen: Shift and click for a line, R for the other corner or to turn a gate, L locks a gate, O calls the men down.
  How it works: "walls" in `Game/README.md`.
- Tests by click and by key: `Hud.Screen.Walls`, `Hud.Screen.WallMen`. There is no record that every test was seen to
  fail before its code.
- Looked at in a match on L_Field: a line with its corner, both walls, a gate over a wall, a crossbow on top, the places.
- Trap: a part must get `SetCanEverAffectNavigation(false)` before its mesh, or an open gate stays shut for the ways.
- The wooden gate (80 gold, 30 s, 300 hits) was proposed here; the owner accepted it (2026-12-27: "preço ok").
- Limits: a line has no aslant part, a piece turned aslant stands alone; the computer opponent neither builds walls
  nor sends men up; a gate over a wall pays nothing back for the pieces it takes; the shapes are plain and the cards
  show letters until the models exist.

## Review

Self-review by Claude; no independent reviewer ran.
