---
id: T101
title: The simulation reads unit values from the Balance files
status: todo
implementer: claude
reviewer: claude
branch: claude/T101-sim-reads-balance
depends_on: [T100, T104]
area: [simulation, gameplay]
scope: [simulation/**, bridge/**, game/**]
validation: [unit]
critics: [critic-architecture, critic-gameplay]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-18 (Claude session, refined with the owner in Q1-Q24). Changing a unit in the Hub changes the game: no hard-coded unit numbers.

## Context

- Values are hard-coded today, e.g. `simulation/human_combat.hpp`.
- Files: `content/balance/units/*.json` with `format`/`version` (T099).

## Requirements

1. Load hits, damage, combat, speed, armor, costs and the supported rules
   for the prototype units from the Balance files at match start.
2. Reject unknown formats or versions with a clear error; keep fixed-point
   determinism.
3. Mark the mechanics the simulation now applies as `implemented`.

## Acceptance checks

- [ ] Test: changing Knight hits in a fixture file changes the simulated Knight.
- [ ] Test: an unknown version is refused.
- [ ] `make -C simulation test` and `game/verify.sh` pass.

## Implementer report

## Review
