---
id: T117
title: Plan and build a definitive game UI layout
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T117-ui-layout
depends_on: [T115, T116]
area: [gameplay, art]
scope: [game/**, hub/**, content/ui/**]
validation: [unit, manual]
critics: [critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-18 (Claude session). The current UI is not good. Use the WBC2 and AoE2 references to decide where
each component sits, then build that layout so development can continue on a
stable UI.

## Requirements

1. A layout proposal in the Hub (wireframe at 1920x1080 and 1280x720):
   resource bar, day/night, minimap, selection panel, command grid (F1-F9,
   Tab pages), production queue with repeat, control groups, hero panel,
   message log, build warning. Compare with WBC2 and AoE2 side by side.
2. Owner approves the proposal before implementation.
3. Implement it in Godot; keep every click and key test green.

## Acceptance checks

- [ ] Owner approval recorded in this file.
- [ ] Godot tests cover each region at both resolutions.

## Implementer report

## Review
