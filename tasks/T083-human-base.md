---
id: T083
title: The complete Human base and army
status: done
implementer: claude      # session opened by the owner, 2026-12-15
reviewer: claude
branch: claude/T083-human-base
depends_on: [T080]
area: [simulation, gameplay]
scope: [game/**, simulation/**, bridge/**, content/prototype/scene.json]
validation: [unit, manual]
critics: [critic-architecture, critic-gameplay, critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Humans build what they build in WBC2: Barracks, Smithy, Stables, Archery Range,
Market, Cathedral, Library and Tower, each with its price, strength, Palace
level and units. The Shrine was never a Human building and goes away.

## Context

`Building.cfg`, side H. `[PRODUCTION]` gives what each building trains and the
Palace it needs, `[DEPENDENCIES]` what each unit needs:
Squire: Archery Range. Knight: Cathedral. Knight Lord: Cathedral and Library.
Catapult: Library. White Mage: Palace 4. Red and Black Mage and the Titan:
Palace 5, one Titan at a time. Pikemen do triple damage to cavalry.

Out of scope: research (T084), walls and the Eyrie with its fliers (T085), and
different walking speeds. Mines belong to T082, so the Market waits for T084.

## Acceptance checks

- Every price, hit point, armor and requirement above matches the reference.
- Red grows through the same buildings and fields a mixed army.
- Every building and recruit has a button and a key, both covered in
  `economy_test.gd`.

## Implementer report

simulation/human_base_test.cpp was written first and failed to compile without
the feature. It replaces progression_test.cpp. Older tests moved from prototype
prices to reference prices. economy_test.gd now walks the whole tree, once by
mouse and once by keyboard. The base and the troops were checked on the desktop.

Deposits in scene.json hold twenty times more, because the old ones could not
pay for a Palace. The opening stock did not change. T082 replaces both.

Not from the reference: splash radius, ground size of each building, and red's
build order. Fog, range and cooldown values stay as before.

## Review

Self-review by the implementing session. No independent reviewer ran.
