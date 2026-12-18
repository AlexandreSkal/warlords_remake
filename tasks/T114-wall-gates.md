---
id: T114
title: Gates in walls: own units pass, enemies do not
status: todo
implementer: claude
reviewer: claude
branch: claude/T114-wall-gates
depends_on: [T113]
area: [gameplay]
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

Owner, 2026-12-18 (Claude session). Walls exist but have no gates. Like Age of Empires, a gate placed in a wall
lets its owner's units through and blocks enemies.

## Requirements

1. A Gate building that replaces wall cells (or is built in a wall line) and
   fits the T106 grid; footprint and price editable in content.
2. Own units path through it (it opens for them); enemies treat it as a wall
   and can attack it. Optional lock order that closes it to everyone.
3. Peasants and the Hero build it; click and key coverage in economy_test.gd.
4. Drawn open/closed in Godot.

## Acceptance checks

- [ ] Test: own units cross a walled line through the gate; enemy units cannot.
- [ ] Test: a destroyed gate leaves a gap.

## Implementer report

## Review
