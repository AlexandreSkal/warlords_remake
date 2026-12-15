---
id: T066
title: Keep recruit buttons active through clicks and add hotkeys
status: done
implementer: codex       # set by the active profile
reviewer: codex
branch: codex/T066-recruit-input
depends_on: []
area: [simulation, gameplay]
scope: [game/**]
validation: [manual]
critics: [critic-architecture, critic-gameplay, critic-ui]
max_attempts: 2
attempts: 1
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
- [x] A held click recruits exactly once.
- [x] Shortcuts respect unlocks and buildings.

## Implementer report
A mouse press spanning two ticks failed to queue a Mercenary because the buttons were hidden on refresh. Keeping visibility stable fixed it. Key 2 initially left the queue empty. Godot now tests keys 2 through 5, locked tiers and wrong-building rejection.

## Review
Independent Codex review approved. Desktop economy and full Godot integration checks passed.
