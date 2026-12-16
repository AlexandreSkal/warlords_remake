---
id: T076
title: Queue movement points with Shift
status: done
implementer: claude      # session opened by the owner, 2026-12-15
reviewer: claude
branch: claude/T076-waypoints
depends_on: [T074]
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

As in Age of Empires 2, Shift plus right-click adds points that the selected
units visit in order, and dots mark where they are going.

## Acceptance checks

- Shift plus right-click on the battlefield or minimap appends a point.
- A plain order of any kind replaces the route.
- Dots show the points left for the selected units and go away on arrival.
- A unit that gets stuck or dies does not stop the rest of the group.

## Implementer report
Failing tests came first in simulation/waypoint_test.cpp and
game/waypoints_test.gd, except for skipping unreachable points, which the first
version already did. With Shift, a click on an enemy or deposit also counts as a
point on the ground.

## Review
Self-review by the implementing session. No independent reviewer ran.
