---
id: T102
title: Start without a Palace, build several, Palace converts, level 3 mines
status: todo
implementer: claude
reviewer: claude
branch: claude/T102-match-start
depends_on: []
area: [simulation, gameplay]
scope: [simulation/**, bridge/**, game/**, content/prototype/**]
validation: [unit, manual]
critics: [critic-gameplay, critic-architecture]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-18 (Claude session, refined with the owner in Q1-Q24). Match start follows the owner's rules and WBC2: the hero starts alone and
founds the base; when the hero dies, Palaces are what is left to convert.

## Context

- `content/prototype/scene.json` places a Palace per team at tick 1 and the
  start mines at level 2 (levels are 1-based: stock 3000/8000/15000).
- WBC2 skirmish start (notes/gameplay.md): one hero, no Palace.

## Requirements

1. No Palace at start for either team; the red AI founds its own.
2. Hero and Peasants build every building, the Palace included. Several
   Palaces are allowed.
3. Every Palace converts mines and buildings within its radius.
4. The four mines around each start are level 3 unless a map says otherwise.
5. The hero's starting conversion radius reaches the four start mines with a
   small margin; it grows with Command.
6. Conversion radii of own hero and Palaces are always drawn.
7. Keep the click and key coverage rule in `game/economy_test.gd` for the
   Palace build.

## Acceptance checks

- [ ] Test: tick 1 has no Palace; hero builds one; a second one is allowed.
- [ ] Test: the hero converts all four start mines from the start position.
- [ ] Test: a Palace converts a mine in range.

## Implementer report

## Review
