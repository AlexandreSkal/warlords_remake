---
id: T080
title: Human towers that shoot and hold a garrison
status: done
implementer: claude      # session opened by the owner, 2026-12-15
reviewer: claude
branch: claude/T080-human-towers
depends_on: [T078]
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

Peasants can build the WBC2 Human Tower (`BWTC`). It shoots by itself, takes
attack orders and holds up to four units that make it stronger. It is the first
step towards the full Human base. The other buildings follow in T081.

## Context

- `buildings.json`, `BWTC`: 350 gold, 250 stone, 300 hits, combat 13, piercing
  damage 25, missile range 12, armor 4/4/4/4/3, build time 75, 3x3 tiles.
- `manual.txt`, "General Controls: Unload": four small or medium land units, and
  the bonuses per unit. Basic infantry +1 speed +3 combat, advanced infantry +2
  and +6, basic missile +10 damage +1 range, advanced missile and spellcasters
  +20 damage +1 range. The attack type follows the units inside.
- `notes/combat.md`: buildings use the missile hit table (`FUN_00522fa0`).

## Acceptance checks

- Price, hits, armor, damage and range come from the reference.
- A finished tower shoots the nearest enemy its team can see, within range.
- An attack order makes it prefer that enemy while it is in range.
- Up to four units enter by right-click. They leave the map, add the manual's
  bonuses and come back on unload or when the tower falls.
- The Tower has a button and a key, both covered in `economy_test.gd`.

## Implementer report

simulation/tower_test.cpp was written first and failed to compile without the
feature, then the whole simulation part was written at once. The tower section
of economy_test.gd was also written first, but was not run before the client
code existed. game/verify.sh passes. Model, range circle, garrison and fireball
were checked on the desktop at 1080p.

Guesses, not reference data: rate of fire, the crew of a fallen tower surviving,
and Peasants and cavalry counting as infantry.

## Review

Self-review by the implementing session. No independent reviewer ran.
