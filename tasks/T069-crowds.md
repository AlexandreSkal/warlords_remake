---
id: T069
title: Stress test armies, relieve congestion and tune opening balance
status: done
implementer: codex       # set by the active profile
reviewer: codex
branch: codex/T069-crowds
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
Move 100 units, exercise a large battle, tune the opening and start farther out.

## Context
The original planner caps selection at 25 and uses one long row.

## Scope
Simulation, Godot, scenario and tests.

## Requirements
Use TDD, retain collision clearance, measure economy and combat and widen initial camera view.

## Acceptance checks
- [x] 100-unit movement, choke and battle verified.
- [x] Balance and zoom checked.

## Implementer report
The old planner rejected 100 units. A tree gate timed out, then stranded units during early iterations. All 100 now reach their slots in 266 ticks on open ground and 989 through the gate, with per-tick separation checks. Mass pursuit peak dropped from 1394 ms to around 2 ms in optimized simulation on pc-gamer. The deterministic 50v50 battle resolves. Auto-targeting respects explicit orders. The old red camp stalled without a shrine before a delayed attack. It now reaches level five and trains a Knight Lord. Adjusted advanced prices, camera and health bars after desktop checks.

## Review
Independent Codex review approved. Full verification and graphical controls, economy, panel, crowd, match and scenario checks passed.
