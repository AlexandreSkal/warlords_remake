---
id: T089
title: Improve wall placement and preview accuracy
status: done
implementer: codex
reviewer: codex
branch: codex/T089-wall-placement
depends_on: [T085]
area: [simulation, gameplay]
scope: [game/**, simulation/**, bridge/**]
validation: [unit, manual]
critics: [critic-architecture, critic-gameplay, critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Make ground placement and wall previews match construction.

## Context

Non-blocking T085 review notes on a0ac9d3.

## Requirements

1. Ignore airborne units for ground placement (simulation/world.hpp:1079).
2. Account for cumulative wall cost in the preview (game/economy.gd:301).
3. Use integer wall geometry (simulation/world.hpp:1358).

## Acceptance checks

- Test placement under a flier, an unaffordable tail and diagonal wall spacing.
- Check both wall inputs and run game/verify.sh.

## Implementer report

## Review

### Codex implementation

simulation/eyrie_test.cpp:285 failed on placement beneath an Eagle.
game/economy_test.gd:54 failed because the fourth section was green with
stone for three. simulation/world.hpp and game/economy.gd now respect the
ground layer and reserve valid section costs. For the geometry refactor,
diagonal and threshold examples passed before and after replacing floating
point projections with integer comparisons. game/verify.sh passed.

### Reviewer (Codex) 1

Approved 0a761ed. Clean game/verify.sh and encoding passed. Windowed Godot showed three green and one red section with 120 stone.
