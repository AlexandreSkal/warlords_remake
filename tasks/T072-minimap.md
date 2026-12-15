---
id: T072
title: Add clickable battlefield minimap
status: done
implementer: codex       # set by the active profile
reviewer: codex
branch: codex/T072-minimap
depends_on: []
area: [simulation, gameplay]
scope: [game/**, simulation/**, content/prototype/**]
validation: [manual]
critics: [critic-architecture, critic-gameplay, critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:             # owner, when the owner must act
owner_action:           # what the owner must do, one line
---

## Goal
Add clickable battlefield minimap.

## Acceptance checks
- Verify player interaction and reset behavior with Godot integration tests.

## Implementer report
The missing minimap failed first. The viewport test now clicks the map and verifies camera centering, zoom, input consumption and reset.

## Review
Independent review found no blockers. Godot integration and desktop checks passed.
