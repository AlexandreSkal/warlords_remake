---
id: T170
title: Cheaper unit movement
status: review
implementer: claude
reviewer: claude
branch: claude/T170-light-movement
depends_on: [T151]
area: [gameplay]
scope: [unreal/**, tasks/T170-light-movement.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Move groups around and through each other in L_TerrainLook.
---

## Goal

Owner request (2026-12-23): start with the lighter unit movement, so larger
armies can walk.

## What it cost

Trace of 300 units, 290 walking: 20 of the 25 ms of a frame were
`CharacterMovementComponent`, about 5 of them overlap queries that nothing
listens to. Standing units cost almost nothing.

## Result

- `RTSUnitMovement`, a world subsystem. Units with `RTSUnitClips` use the
  engine's nav mesh walking: no capsule sweeps, no overlap events, feet
  traced to the ground.
- Units no longer block each other. They push apart where they overlap and
  step aside, each to its own side, when about to meet (`RTSUnitSpacing`).
- `warlords.LightMovement 0` in the console puts the old way back.

## Validation

- Tests `Warlords.RTSUnits.Spacing` and `.Movement` failed on a stub, pass
  now, with the six older tests.
- `time_army.py`, ms per frame:

  | | old | light |
  |---|---|---|
  | 300 units standing | 11.9 | 11.8 |
  | 300 walking, there and back | 25.2, 32.7 | 15.0, 14.9 |
  | 600 walking, there and back | 48.0, 48.2 | 18.3, 16.0 |
- `check_crowd.py`, two groups of 50 that trade places: before, they jammed
  and 17 arrived; now 98 do. One of the others starts against a house, off
  the nav mesh, and stays there both ways. While crossing at most 18 are
  partly inside another unit, 2 of them more than half.
- Feet: -5 to 5 cm from the ground (2 to 18 before).
- 100 units sent to one point come to rest, none inside another.
- Arriving at a unit still interacts; `check_move.py` 4 of 4; clicks 40 of 40;
  selection as expected.

## Known limits

- A unit pushed while it stands slides without a step animation.
- Units keep to the nav mesh: obstacles that appear in play must change it.
