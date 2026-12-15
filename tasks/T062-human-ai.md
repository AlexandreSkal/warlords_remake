---
id: T062
title: Separate Human workers from troops and fund enemy recruitment
status: done
implementer: codex       # set by the active profile
reviewer: codex
branch: codex/T062-human-ai
depends_on: []
area: [simulation, gameplay]
scope: [simulation/**, bridge/**, game/**, content/prototype/**]
validation: [manual]
critics: [critic-architecture, critic-gameplay, critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:             # owner, when the owner must act
owner_action:           # what the owner must do, one line
---

## Goal

Use named Human units and enable the red economy in the match.

## Context

T061 has a tactical opponent. Both armies should use the same economic rules.

## Scope

Simulation, scenario, bridge, desktop and tests.

## Requirements

1. Use TDD. Restrict gathering and construction to capable workers.
2. Keep team balances separate and require paid production for reinforcements.

## Acceptance checks

- [x] Test worker and military permissions and ownership.
- [x] Verify the AI harvests, builds, pays for recruits and attacks.
- [x] Run standalone and desktop regression checks.

## Implementer report

TDD failures covered role permissions, worker travel, team spending, missing AI production, live camp, role snapshots and Peasant recruitment. Standalone human, economy, fixture and Godot desktop checks passed. Inspected red camp at tick 599. Sanitizers passed. Human names come from content/races/humans. Prototype stats and shapes remain provisional.

## Review

Initial review flagged identical Knight and Peasant combat stats despite different costs and utility.
Regression failed on equal health and damage. Shared Peasant defaults now give starting and recruited workers 75 HP and 10 damage. The Knight survives the opening group fight alone and can finish the match.
Independent follow-up review approved. Full verification passed on pc-gamer.
