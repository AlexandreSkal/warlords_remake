---
id: T054
title: Connect Godot to the C++ simulation through GDExtension
status: done
implementer: codex
reviewer: codex
branch: codex/T054-bridge
depends_on: [T050, T051, T052, T053]
area: [simulation]
scope: [game/**, bridge/**, simulation/**, AGENTS.md]
validation: [manual]
critics: [critic-architecture]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:             # owner, when the owner must act
owner_action:           # what the owner must do, one line
---

## Goal

Display the JSON scenario through a replaceable engine adapter.

## Context

Godot 4 prototype, Phase 1. See content/knowledge/simulation-architecture.md.
Player controls, combat and networking are deferred.

## Scope

game/**, bridge/**, simulation/**, AGENTS.md

## Requirements

1. Pin compatible godot-cpp bindings and document build steps and module locations. Stage the fixture from its single source. Drive ticks with an accumulator and map snapshot IDs to placeholder instances. Keep rules in C++ and include reset.
2. Follow home-repo-tdd for behavior changes. Record commands and results for independent review.

## Acceptance checks

- [x] Different frame schedules reaching the same tick match standalone snapshots. Reset leaves no duplicate nodes.
- [x] The main scene shows two units and one building from JSON. Standalone tests still build without the adapter.

## Implementer report

scenario_test.gd first failed with Missing WarlordsSimulation extension then Main scene cannot advance. First cold import crashed. Seeding extension discovery before import fixed cold startup. bridge/build.sh, game/smoke.sh, standalone tests and scenario_test.gd passed. Verified 1080p after scene readiness, repeated reset and two frame schedules.

## Review

Independent read-only Codex review approved. Coordinator verified acceptance checks.
