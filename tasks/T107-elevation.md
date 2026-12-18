---
id: T107
title: Elevation: three heights, slope speed and high-ground shots
status: todo
implementer: claude
reviewer: claude
branch: claude/T107-elevation
depends_on: [T106]
area: [simulation, gameplay, art]
scope: [simulation/**, bridge/**, game/**, content/prototype/**]
validation: [unit, manual]
critics: [critic-gameplay, critic-architecture]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-18 (Claude session, refined with the owner in Q1-Q24). Terrain height matters and is visible.

## Requirements

1. Three heights per cell (low, middle, high), joined by ramps, drawn so the
   difference is visible.
2. Speed x0.8 uphill and x1.2 downhill.
3. Ranged attacks from a higher cell deal x1.2 to a lower target.
4. All values editable in the high-ground and slope mechanics.

## Acceptance checks

- [ ] Test: uphill and downhill speeds.
- [ ] Test: ranged x1.2 from high to low; melee unchanged.

## Implementer report

## Review
