---
id: T067
title: Exercise every economy action by click and shortcut
status: todo
implementer: codex       # set by the active profile
reviewer: codex
branch: codex/T067-dual-input
depends_on: []
area: [simulation, gameplay]
scope: [game/**, AGENTS.md]
validation: [manual]
critics: [critic-architecture, critic-gameplay, critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:             # owner, when the owner must act
owner_action:           # what the owner must do, one line
---

## Goal
Keep mouse and keyboard coverage mandatory for construction, recruitment and upgrades.

## Context
T066 caught a lost mouse release during a simulation tick.

## Scope
Godot economy tests and repository guidance.

## Requirements
Use viewport events and check actual outcomes on both paths.

## Acceptance checks
- [ ] Exercise both buildings, Palace upgrades and all seven recruits twice.

## Implementer report

## Review
