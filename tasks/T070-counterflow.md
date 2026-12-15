---
id: T070
title: Test opposing armies using the same gate
status: in-progress
implementer: codex       # set by the active profile
reviewer: codex
branch: codex/T070-counterflow
depends_on: []
area: [simulation, gameplay]
scope: [game/**, simulation/**, content/prototype/**]
validation: [manual]
critics: [critic-architecture, critic-gameplay, critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:             # owner, when the owner must act
owner_action:           # what the owner must do, one line
---

## Goal
Verify opposing 50-unit armies crossing the same narrow passage.

## Context
T069 tested one-way travel and open-field combat.

## Scope
Simulation and tests.

## Requirements
Use TDD and preserve collision clearance while both sides move.

## Acceptance checks
- [ ] Both groups cross and regroup within a bounded time.

## Implementer report

## Review
