---
id: T112
title: Find and fix why only two towers can be built
status: todo
implementer: claude
reviewer: claude
branch: claude/T112-tower-limit
depends_on: []
area: [gameplay]
scope: [simulation/**, bridge/**, game/**]
validation: [unit, manual]
critics: [critic-gameplay, critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-18 (Claude session). The owner cannot build a third tower; every game stops at two.

## Context

- No tower cap was found in `simulation/world.hpp`. Tower price is 350 gold +
  250 crystal (`human_buildings.hpp`); a match starts with 300 of each.

## Requirements

1. Reproduce in a test (sim and Godot, click and key) what blocks the third tower.
2. Fix the cause. If it is a real rule (price, placement, cap), the game must say
   why the order is refused instead of doing nothing.
3. Check other buildings for the same block.

## Acceptance checks

- [ ] A test builds three or more towers with enough resources.
- [ ] A refused build shows its reason in the UI.

## Implementer report

## Review
