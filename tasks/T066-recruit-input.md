---
id: T066
title: Keep recruit buttons active through clicks and add hotkeys
status: in-progress
implementer: codex       # set by the active profile
reviewer: codex
branch: codex/T066-recruit-input
depends_on: []
area: [simulation, gameplay]
scope: [game/**]
validation: [manual]
critics: [critic-architecture, critic-gameplay, critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:             # owner, when the owner must act
owner_action:           # what the owner must do, one line
---

## Goal
Make advanced recruitment reliable with mouse and keyboard.

## Context
The previous test emitted the signal directly.

## Scope
Godot UI, integration tests and controls documentation.

## Requirements
Preserve button presses across ticks and show keyboard shortcuts.

## Acceptance checks
- [ ] A held click recruits exactly once.
- [ ] Shortcuts respect unlocks and buildings.

## Implementer report

## Review
