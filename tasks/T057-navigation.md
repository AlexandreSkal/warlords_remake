---
id: T057
title: Avoid obstacles and move units in formation
status: in-progress
implementer: codex       # set by the active profile
reviewer: codex
branch: codex/T057-navigation
depends_on: []
area: [simulation, gameplay]
scope: [simulation/**, bridge/**, game/**, content/prototype/**]
validation: [manual]
critics: [critic-architecture, critic-gameplay]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:             # owner, when the owner must act
owner_action:           # what the owner must do, one line
---

## Goal

Route units around buildings, trees and one another while keeping group orders coordinated.

## Context

T056 direct movement ignores geometry. Preserve fixed ticks and portable simulation.

## Scope

Simulation, bridge, prototype fixture and game.

## Requirements

1. Use TDD and deterministic collision checks. Share tree positions with rendering.
2. Assign group slots, keep spacing in open ground and regroup after detours.

## Acceptance checks

- [ ] Test per-tick clearance and arrival around obstacles and other units.
- [ ] Test group movement, blocked clicks, boundaries, redirects and reset.
- [ ] Run desktop and standalone checks.

## Implementer report

Pending.

## Review

Pending.
