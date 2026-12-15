---
id: T063
title: Replace fallen enemy workers and expand the opening map
status: in-progress
implementer: codex       # set by the active profile
reviewer: codex
branch: codex/T063-recovery
depends_on: []
area: [simulation, gameplay]
scope: [simulation/**, bridge/**, game/**, content/prototype/**]
validation: [manual]
critics: [critic-architecture, critic-gameplay, critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:             # owner, when the owner must act
owner_action:           # what the owner must do, one line
---

## Goal
Give both Human camps room to grow and restore enemy gathering after a worker loss.

## Context
T062 introduced team balances and Peasant queues.

## Scope
Simulation, prototype scene and Godot presentation and tests.

## Requirements
Reserve replacement funds, use normal training, separate the camps and delay contact.

## Acceptance checks
- [ ] Paid replacement resumes work without duplicate orders.
- [ ] Larger playable map and longer opening verified with TDD.

## Implementer report

## Review
