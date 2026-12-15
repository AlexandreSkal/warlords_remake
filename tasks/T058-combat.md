---
id: T058
title: Add basic unit combat and health
status: in-progress
implementer: codex       # set by the active profile
reviewer: codex
branch: codex/T058-combat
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

Make unit combat playable in the existing prototype.

## Context

T057 provides fixed ticks, group movement and collision avoidance.

## Scope

Simulation, bridge, scenario and Godot presentation.

## Requirements

1. Use TDD for attack orders, approach, retaliation, damage, death and health display.
2. Keep rules deterministic in C++. Use original placeholders and editable stats.

## Acceptance checks

- [ ] Enemies take damage at fixed intervals in range. No friendly fire.
- [ ] Ground orders cancel attacks. Dead units stop acting, blocking and appearing.
- [ ] Desktop input, health feedback, reset and existing navigation checks pass.

## Implementer report

Pending.

## Review

Pending.
