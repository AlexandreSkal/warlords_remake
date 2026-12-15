---
id: T061
title: Add enemy decisions and match outcomes
status: in-progress
implementer: codex
reviewer: codex
branch: codex/T061-match
depends_on: [T060]
area: [simulation, gameplay]
scope: [simulation/**, game/**, bridge/**, content/prototype/**]
validation: [manual]
critics: [critic-architecture, critic-gameplay, critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:             # owner, when the owner must act
owner_action:           # what the owner must do, one line
---

## Goal

Give the red opponent autonomous tactical orders and resolve the match.

## Context

The T059 economy demo uses a portable fixed-tick core.

## Scope

Simulation, Godot, bridge and scenario.

## Requirements

1. Use TDD, keep decisions deterministic and verify desktop behavior.

## Acceptance checks

- [ ] Test autonomous attacks and retargeting.
- [ ] Test victory, defeat, simultaneous elimination, freeze and restart.

## Implementer report

Pending.

## Review

Pending.
