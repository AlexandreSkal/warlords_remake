---
id: T059
title: Connect gathering, building and recruitment
status: done
implementer: codex       # set by the active profile
reviewer: codex
branch: codex/T059-economy
depends_on: []
area: [simulation, gameplay, data]
scope: [simulation/**, bridge/**, game/**, content/prototype/**]
validation: [manual]
critics: [critic-architecture, critic-gameplay, critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:             # owner, when the owner must act
owner_action:           # what the owner must do, one line
---

## Goal

Make resources, construction and production playable in the desktop prototype.

## Context

T058 provides combat. The economy notes describe gold, stone, metal and crystal.

## Scope

Simulation, scenario data, bridge, Godot and verification.

## Requirements

1. Use TDD for the portable rules and desktop controls.
2. Show balances, costs, progress and failures. Preserve combat and navigation.

## Acceptance checks

- [x] Gathering requires arrival, stops on new orders and depletes deposits.
- [x] Construction validates footprint and funds before spending.
- [x] Ready buildings train controllable units over time with safe spawning.
- [x] Play the full loop via Godot input and verify reset.

## Implementer report

Red checks covered missing gathering, building and training, missing fixture balances and bridge, blocked desktop placement, recruitment and adept appearance. make -C simulation economy, game/verify.sh and graphical economy_test.gd passed. Verified four deposits, distinct worker spots, construction, two building types, queues, blocked exit retry and reset.

## Review

First review requested a regression check for buildings covering reserved gathering spots.
The new test failed at can_build before the fix. The economy suite now passes, including release on reassignment and unchanged funds on rejection.
Independent read-only Codex follow-up approved the fix. Full simulation and graphical economy checks passed.
