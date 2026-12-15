---
id: T064
title: Train workers at Human keeps and resolve damage from reference stats
status: in-progress
implementer: codex       # set by the active profile
reviewer: codex
branch: codex/T064-keeps
depends_on: []
area: [simulation, gameplay]
scope: [simulation/**, bridge/**, game/**, content/prototype/**]
validation: [manual]
critics: [critic-architecture, critic-gameplay, critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:             # owner, when the owner must act
owner_action:           # what the owner must do, one line
---

## Goal
Give both camps a main base with health and worker recruitment.

## Context
Use local Human unit, building and combat tables as references.

## Scope
Simulation, bridge, prototype scenario and Godot UI.

## Requirements
Move worker queues to main bases, support attacks and destruction, preserve AI recovery.

## Acceptance checks
- [ ] Team-owned bases and training verified with TDD.
- [ ] Reference damage and destruction verified in simulation and Godot.

## Implementer report

## Review
