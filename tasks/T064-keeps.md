---
id: T064
title: Train workers at Human keeps and resolve damage from reference stats
status: done
implementer: codex       # set by the active profile
reviewer: codex
branch: codex/T064-keeps
depends_on: []
area: [simulation, gameplay]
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
Give both camps a main base with health and worker recruitment.

## Context
Use local Human unit, building and combat tables as references.

## Scope
Simulation, bridge, prototype scenario and Godot UI.

## Requirements
Move worker queues to main bases, support attacks and destruction, preserve AI recovery.

## Acceptance checks
- [x] Team-owned bases and training verified with TDD.
- [x] Reference damage and destruction verified in simulation and Godot.

## Implementer report
Human, match, combat and fixture tests exposed barracks recruitment, premature elimination, placeholder stats and missing Palaces. Godot tests caught missing structure health and a clipped Palace bar. Verified both queues, typed damage, siege outcomes, mouse targeting and the opening frame. Prototype ranges and unresolved missile modifiers documented in simulation/README.md.

## Review
Independent Codex review approved. Graphical checks passed. A direct early raid check confirmed red replaced its worker before building the barracks.
