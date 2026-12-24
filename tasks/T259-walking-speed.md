---
id: T259
title: Units walk at the WBC2 speed for their Speed value
status: review
implementer: claude
reviewer: claude
branch: claude/T259-walking-speed
depends_on: [T255]
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/**, content/mechanics/move-speed.json]
validation: [unit]
critics: [critic-gameplay]
max_attempts: 2
attempts: 0
---

## Goal

Walking speed matches the Speed value with WBC2's proportion (T248, 34).

## Requirements

1. The WBC2 table with 2 m a cell: Speed 4 walks 3.3 m/s.
2. Research, hero and fear change points of Speed; slopes and groups change the
   walk only.

## Acceptance checks

- [x] The table and the points are tested.
- [x] A group still walks at its slowest.

## Implementer report

`WarPace` turns points into cm/s from `content/mechanics/move-speed.json`.
`UWarUnit::AddSpeed` adds points by reason. `War::SpeedPoint` is gone.

Not changed: the art rule of 50 cm/s a point (`content/art/unit-standard.json`)
and its Hub check. At the new speeds the jog of 208 cm/s plays 1.6 times as fast
for Speed 4 (1.5 is the limit of the rule) and twice for the Hero. The Runner's
sprint (411 cm/s) fits both and all share the skeleton. Proposed as T260.

## Review
