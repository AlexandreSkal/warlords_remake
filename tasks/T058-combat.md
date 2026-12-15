---
id: T058
title: Add basic unit combat and health
status: done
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

- [x] Enemies take damage at fixed intervals in range. No friendly fire.
- [x] Ground orders cancel attacks. Dead units stop acting, blocking and appearing.
- [x] Desktop input, health feedback, reset and existing navigation checks pass.

## Implementer report

Red checks covered missing attack orders, retaliation, pursuit, casualties, invalid stats, native snapshots, enemy selection and damage display. Standalone combat and fixture tests, game/verify.sh and graphical controls_test.gd passed. Inspected real-time damage at 1080p. Prototype balance favors two allies over one opponent.

## Review

Independent Codex review approved. Address and undefined behavior sanitizer checks passed for combat.
