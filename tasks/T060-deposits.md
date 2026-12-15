---
id: T060
title: Block movement through resource deposits
status: done
implementer: codex
reviewer: codex
branch: codex/T060-deposits
depends_on: []
area: [simulation, gameplay]
scope: [simulation/**, game/**, bridge/**, content/prototype/**]
validation: [manual]
critics: [critic-architecture, critic-gameplay, critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:             # owner, when the owner must act
owner_action:           # what the owner must do, one line
---

## Goal

Make stocked deposits solid before introducing enemy AI.

## Context

The T059 economy demo uses a portable fixed-tick core.

## Scope

Simulation, Godot, bridge and scenario.

## Requirements

1. Use TDD, keep decisions deterministic and verify desktop behavior.

## Acceptance checks

- [x] Test per-tick clearance and depletion.
- [x] Preserve access for gathering and production.

## Implementer report

make -C simulation economy first failed on deposit penetration. Adjusted gathering offsets, moved crystal and a foreground tree after the formation regression. Verified per-tick clearance, depletion, 100 group orders, game/verify.sh, desktop economy and camera capture.

## Review

Initial review caught scheduled spawns inside stocked deposits. Regression failed on clearance and passed after relocation.
Independent follow-up approved. Full verification passed.
