---
id: T088
title: Special abilities of Human units
status: done
implementer: claude
reviewer: codex
branch: claude/T088-human-special-abilities
depends_on: [T084, T087]
area: [simulation, gameplay]
scope: [game/**, simulation/**, bridge/**]
validation: [unit, manual]
critics: [critic-architecture, critic-gameplay, critic-ui]
max_attempts: 2
attempts: 1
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

Claude, 2026-12-17 (manual session, no independent reviewer ran).

- Terror (`terrifies()`, `World::frighten()`): a blow from a Sirian or Dragon
  makes the struck enemy unit run 10 units straight away for
  `compressed(15)` ticks at -2 speed. It drops its target and cannot attack
  or retaliate meanwhile. Heroes and other terror-causers are immune. There
  is no resistance roll: the reference uses morale, which the prototype lacks.
- Heal Group (`World::heal_group()`): 50 points to every hurt ally within 6
  units of a White Mage. The 15 mana are modelled as a `compressed(15)`
  recovery time, so no mana pool was added. Idle White Mages cast it by
  themselves (`heal_on_their_own()`).
- UI: Q or the Heal Group button with White Mages selected (Q studies only
  when a building is selected). Terrified units show a violet health bar.
- Tests: `simulation/ability_test.cpp` (failed first: no `terrified`) and
  `exercise_heal` in `game/economy_test.gd`, by button and by key.
  `game/verify.sh` passes. Not checked on screen: Godot screenshots came out
  blank from this session.
- Left for T096: Sirian explosion on death, Cure, Ring of Fire, Resist Fire,
  Hand of Ice, Drain Mana, mana per kill, and mages converting buildings
  (that last one goes with T095).

## Review
