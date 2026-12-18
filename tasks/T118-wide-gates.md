---
id: T118
title: Four-cell gates that turn with the wall, AoE2 style
status: todo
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

- [ ] Test: a 4-cell gate placed over a straight wall replaces 4 wall cells
      in the wall's direction; a bend refuses it with a reason.
- [ ] Test: 4 own units cross a walled line side by side faster than through
      one cell; enemies cannot cross.
- [ ] Test: R turns the ghost on free ground.
- [ ] `make -C simulation test` and `game/verify.sh` pass.

## Implementer report

## Review
