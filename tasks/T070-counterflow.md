---
id: T070
title: Test opposing armies using the same gate
status: done
implementer: codex       # set by the active profile
reviewer: codex
branch: codex/T070-counterflow
depends_on: []
area: [simulation, gameplay]
scope: [game/**, simulation/**, content/prototype/**]
validation: [manual]
critics: [critic-architecture, critic-gameplay, critic-ui]
max_attempts: 2
attempts: 1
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
- [x] Both groups cross and regroup within a bounded time.

## Implementer report
Initially neither side regrouped within 1800 ticks. Paired right-hand approaches now pass both orientations and a 10-tick offset. Checks include per-tick separation, tree clearance, stationary opponents and late orders. Gate combat still progressed after 3600 ticks and finished at 6819 after bounding pursuit searches. Aligned, two-lane passages with room on exit are the tested scope.

## Review
Independent Codex review approved. Full simulation and Godot suite passed.
