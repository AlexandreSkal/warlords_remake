---
id: T052
title: Load original prototype entities from JSON
status: done
implementer: codex
reviewer: codex
branch: codex/T052-fixtures
depends_on: [T051]
area: [data, simulation]
scope: [simulation/**, content/prototype/**]
validation: [manual]
critics: [critic-data, critic-architecture]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:             # owner, when the owner must act
owner_action:           # what the owner must do, one line
---

## Goal

Define a small scene fixture shared by standalone tests and Godot.

## Context

Godot 4 prototype, Phase 1. See content/knowledge/simulation-architecture.md.
Player controls, combat and networking are deferred.

## Scope

simulation/**, content/prototype/**

## Requirements

1. Document a versioned JSON format with type IDs, spawn ticks and positions for two units and a building. Validate before creating commands. Keep asset paths outside the core.
2. Follow home-repo-tdd for behavior changes. Record commands and results for independent review.

## Acceptance checks

- [x] Loading the fixture produces the expected three entities. Editing one coordinate changes the snapshot without recompiling.
- [x] Reject duplicate IDs, malformed JSON and invalid coordinates with actionable errors and no partial state.

## Implementer report

make -C simulation test passed after missing fixture loader and invalid scenario accepted failures. Checked coordinate changes, duplicate IDs, malformed JSON, invalid coordinates and unchanged state.

## Review

Independent read-only Codex review approved. Coordinator verified acceptance checks.
