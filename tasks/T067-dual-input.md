---
id: T067
title: Exercise every economy action by click and shortcut
status: done
implementer: codex       # set by the active profile
reviewer: codex
branch: codex/T067-dual-input
depends_on: []
area: [simulation, gameplay]
scope: [game/**, AGENTS.md]
validation: [manual]
critics: [critic-architecture, critic-gameplay, critic-ui]
max_attempts: 2
attempts: 1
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
- [x] Exercise both buildings, Palace upgrades and all seven recruits twice.

## Implementer report
The paired scenario exposed an order-dependent Knight assertion. Select the new friendly Knight by role instead. Verified viewport button holds and keyboard events for every recruit, both buildings and all four Palace upgrades. Tests only, no gameplay changes.

## Review
Independent Codex review approved. The suite caught both missing shortcuts and lost mouse clicks against the pre-T066 UI. Current Godot desktop and headless tests passed.
