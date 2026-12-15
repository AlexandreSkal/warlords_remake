---
id: T068
title: Add a contextual command panel with stances and formations
status: done
implementer: codex       # set by the active profile
reviewer: codex
branch: codex/T068-command-panel
depends_on: []
area: [simulation, gameplay]
scope: [game/**, simulation/**, bridge/**]
validation: [manual]
critics: [critic-architecture, critic-gameplay, critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:             # owner, when the owner must act
owner_action:           # what the owner must do, one line
---

## Goal
Make RTS commands discoverable through a clickable bottom panel.

## Context
Use original graphics with familiar selection and formation conventions.

## Scope
Godot, simulation and native bridge.

## Requirements
Show selection health and context actions, Palace upgrades, unit stances and formations. Defer minimap.

## Acceptance checks
- [x] Verify commands through clicks and shortcuts and inspect the desktop UI.

## Implementer report
Combat and navigation tests initially lacked stance and column commands. The UI test caught missing buttons and obscured resource nodes. The economy test exposed clipped buttons. Full verification and desktop panel and economy checks passed after adjusting layout and camera. No minimap.

## Review
Independent Codex review approved. Desktop controls, scenario, match, economy and panel checks passed.
