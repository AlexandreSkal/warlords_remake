---
id: T051
title: Build a standalone fixed-tick C++ simulation
status: done
implementer: codex
reviewer: codex
branch: codex/T051-core
depends_on: []
area: [simulation]
scope: [simulation/**]
validation: [manual]
critics: [critic-architecture]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:             # owner, when the owner must act
owner_action:           # what the owner must do, one line
---

## Goal

Verify that a future frontend can run the same simulation without Godot.

## Context

Godot 4 prototype, Phase 1. See content/knowledge/simulation-architecture.md.
Player controls, combat and networking are deferred.

## Scope

simulation/**

## Requirements

1. Provide standalone build and test commands. Implement reset, integer ticks, a scheduled spawn command and read-only snapshots with stable IDs and integer coordinates. Keep clocks, rendering and engine headers outside the core.
2. Follow home-repo-tdd for behavior changes. Record commands and results for independent review.

## Acceptance checks

- [x] Build and run tests without Godot or graphics libraries.
- [x] Two identical command logs yield identical ordered snapshots after 100 ticks. Reset reproduces the initial state and no entity appears before its scheduled tick.

## Implementer report

make -C simulation test failed first on missing World, then reset and tick, then a tick-zero command blocked spawning. All passed after fixes including 100-tick replay.

## Review

Independent read-only Codex review approved. Coordinator verified acceptance checks.
