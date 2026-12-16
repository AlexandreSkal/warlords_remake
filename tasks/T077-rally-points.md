---
id: T077
title: Set rally flags for buildings
status: done
implementer: claude      # session opened by the owner, 2026-12-15
reviewer: claude
branch: claude/T077-rally-points
depends_on: [T076]
area: [simulation, gameplay]
scope: [game/**, simulation/**, bridge/**]
validation: [unit, manual]
critics: [critic-architecture, critic-gameplay, critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Right-clicking with a production building selected plants a flag. Its recruits
walk there when they spawn.

## Acceptance checks

- Works for the Palace, barracks and shrine, on the battlefield and minimap.
- The flag shows while its building is selected. Right-clicking the building
  removes it.
- Peasants sent to a deposit gather from it.

## Implementer report
Failing tests came first in simulation/waypoint_test.cpp and
game/waypoints_test.gd. Dots and flags were checked in desktop captures, on
visible ground and over the fog. Flags can be planted during construction.
The red camp does not use flags.

## Review
Self-review by the implementing session. No independent reviewer ran.
