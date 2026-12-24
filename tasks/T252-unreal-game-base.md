---
id: T252
title: Base of the game in Unreal: sides, units, orders, values
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T252-unreal-game-base
depends_on: []
area: [simulation, gameplay]
scope: [unreal/**, content/balance/**]
validation: [unit, manual]
critics: [critic-architecture]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-24 (T248): the base every mechanic builds on, so that they can
then be written in parallel.

## Requirements

1. C++ in the Unreal project, server side decides, tests first.
2. Values come from `content/`; a missing or broken file is named.
3. Sides with resources, units with health and owner, one queue of orders.
4. The current map, camera, selection and unit drawing keep working.

## Acceptance checks

- [ ] Automation tests fail before and pass after.
- [ ] A unit takes orders and dies in a running game.

## Implementer report

## Review
