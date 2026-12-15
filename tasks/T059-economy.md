---
id: T059
title: Connect gathering, building and recruitment
status: in-progress
implementer: codex       # set by the active profile
reviewer: codex
branch: codex/T059-economy
depends_on: []
area: [simulation, gameplay, data]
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

Make resources, construction and production playable in the desktop prototype.

## Context

T058 provides combat. The economy notes describe gold, stone, metal and crystal.

## Scope

Simulation, scenario data, bridge, Godot and verification.

## Requirements

1. Use TDD for the portable rules and desktop controls.
2. Show balances, costs, progress and failures. Preserve combat and navigation.

## Acceptance checks

- [ ] Gathering requires arrival, stops on new orders and depletes deposits.
- [ ] Construction validates footprint and funds before spending.
- [ ] Ready buildings train controllable units over time with safe spawning.
- [ ] Play the full loop via Godot input and verify reset.

## Implementer report

Pending.

## Review

Pending.
