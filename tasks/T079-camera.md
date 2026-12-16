---
id: T079
title: Show more of the battlefield
status: done
implementer: claude      # session opened by the owner, 2026-12-15
reviewer: claude
branch: claude/T079-camera
depends_on: [T078]
area: [gameplay, simulation]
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

The camera starts farther away and zooms out much further, as in Warlords
Battlecry 2 and Age of Empires. A civilization may field 200 to 400 units
(owner, 2026-12-15), so a large army must fit on the screen and obey orders.

## Acceptance checks

- The whole map fits at the farthest zoom, without clipped ground.
- Health bars shrink with the units instead of covering them.
- One order moves 400 selected units.

## Implementer report
The view height went from 21 to 34 world units at the start and from 28 to 62
at the farthest. Failing tests came first in game/camera_test.gd and
crowd_test.cpp. Orders for more than 100 units used to be ignored silently. The
native library is now built with -O2. Desktop captures at 1080p covered the
opening, and 300 units at both zooms, at about 2 ms per tick while standing.

Not measured: a battle with 400 units on each side.

## Review
Self-review by the implementing session. No independent reviewer ran.
