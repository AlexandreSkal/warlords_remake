---
id: T069
title: Stress test armies, relieve congestion and tune opening balance
status: in-progress
implementer: codex       # set by the active profile
reviewer: codex
branch: codex/T069-crowds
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
Move 100 units, exercise a large battle, tune the opening and start farther out.

## Context
The original planner caps selection at 25 and uses one long row.

## Scope
Simulation, Godot, scenario and tests.

## Requirements
Use TDD, retain collision clearance, measure economy and combat and widen initial camera view.

## Acceptance checks
- [ ] 100-unit movement, choke and battle verified.
- [ ] Balance and zoom checked.

## Implementer report

## Review
