---
id: T088
title: Special abilities of Human units
status: todo
implementer: claude
reviewer: codex
branch: codex/T088-human-special-abilities
depends_on: [T084, T087]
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

The Human units that stand out in WBC2 for more than their numbers do so here.

## Context

From `units.json` and `manual.txt` ("Psychological Effects"):

- Sirian and the Dragon cause Terror: enemies run away for 15 s at -2 speed. The
  Sirian also explodes on death.
- White Mage: Cure and Heal Group. Red Mage: Ring of Fire and Resist Fire. Black
  Mage: Hand of Ice and Drain Mana, and 5 mana per kill. All three convert
  buildings. Spell data is in `spells.json`.

Splash, the Pikeman's triple damage and the Titan ignoring armor are done (T083).

## Requirements

1. Start with Terror and Heal Group, each with its own test. Add mana only if
   the spells need it, and keep the other spells for a follow-up task if this
   one grows too large.
2. Durations use the compressed clock, `compressed()` in `human_buildings.hpp`.
3. Spells with a target have a button and a key. Idle White Mages heal by
   themselves.

## Acceptance checks

- [ ] Simulation tests that failed first for each ability.
- [ ] Buttons and keys covered in `game/economy_test.gd`.
- [ ] `game/verify.sh` passes and the effects are visible on screen.

## Implementer report

## Review
