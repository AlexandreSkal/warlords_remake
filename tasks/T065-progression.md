---
id: T065
title: Upgrade Palaces and unlock Human troops on a larger map
status: done
implementer: codex       # set by the active profile
reviewer: codex
branch: codex/T065-progression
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
Add paid Palace progression and remove the obsolete neutral tower.

## Context
Use five Human Palace levels and prototype resource costs.

## Scope
Simulation, bridge, Godot and scenario.

## Requirements
Support both camps, gated recruits, visible progress and a larger battlefield.

## Acceptance checks
- [x] TDD on paid levels, unlocks, UI and expanded map.

## Implementer report
Progression tests initially lacked upgrade and recruitment APIs. Fixture checks caught missing enemy upgrades, old bounds and unknown names. Godot controls and economy tests exposed the old pan limit and ignored U key. All targeted checks passed. Visually inspected Palace selection on desktop.

## Review
Independent Codex review approved. Full verification and graphical controls, economy and match checks passed.
