---
id: T061
title: Add enemy decisions and match outcomes
status: done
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

- [x] Test autonomous attacks and retargeting.
- [x] Test victory, defeat, simultaneous elimination, freeze and restart.

## Implementer report

Red tests covered missing tactical orders, outcomes, configured countdown, native match state and result panel. make -C simulation match and game/verify.sh passed. Graphical match_test.gd verified defeat, Enter reset and victory. Inspected starting and final views. Automatic red orders start after 30 seconds. Units on the field determine the outcome.

## Review

Independent read-only Codex review approved. Match tests passed under address and undefined behavior sanitizers.
