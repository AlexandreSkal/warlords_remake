---
id: T074
title: Add control groups and refine the HUD
status: done
implementer: claude      # owner asked for Claude directly, 2026-12-15
reviewer: claude
branch: claude/T074-control-groups
depends_on: [T073]
area: [simulation, gameplay]
scope: [game/**, simulation/**, content/prototype/**]
validation: [unit, manual]
critics: [critic-architecture, critic-gameplay, critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:             # owner, when the owner must act
owner_action:           # what the owner must do, one line
---

## Goal
Add control groups and refine the HUD.

## Requirements
1. Ctrl+digit saves the selection as one of ten groups, Shift+digit adds to
   it, the digit recalls it and a double press centres the camera.
2. A group may hold a building. With a barracks or shrine selected, 2 through
   5 keep recruiting (project rule). Other digits still recall.
3. The HUD lists saved groups with their living members. Clicking recalls.
4. The HUD shows idle Peasants. Its button or the period key cycles them.
5. Right-clicking the minimap orders the selection to that place.

## Acceptance checks
- Verify player interaction and reset behavior with Godot integration tests.

## Implementer report
Each requirement had a failing test first in game/groups_test.gd, plus
human_test.cpp for the idle rule. Selecting through a group or the Idle button
also cancels a pending building placement. The HUD was checked in a desktop
capture at 960x540.

Key conflict: 2 through 5 recruit only while a barracks or shrine is selected,
so a group on those digits needs a click on its button from there.

## Review
Self-review by the implementing session against the architecture, gameplay and UI
checklists. No independent reviewer ran.
