---
id: T096
title: Remaining Human spells and the Sirian explosion
status: done
implementer: claude
reviewer: codex
branch: claude/T096-mage-spells
depends_on: [T088]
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

Split from T088. The Human casters and the Sirian get the rest of their WBC2
abilities.

## Context

- T088 added Terror and Heal Group (cooldown in place of mana).
- `reverse-engineering/extracted/spells.json`: Cure, Ring of Fire, Resist
  Fire, Hand of Ice, Drain Mana. `units.json`: Black Mage gains 5 mana per
  kill; the Sirian explodes on death.
- Mages converting buildings belongs with T095.

## Requirements

1. Decide whether a mana pool is needed now that several spells share a caster.
2. Each spell with a target has a button and a key that do not clash with the
   existing ones (Q is Heal Group for White Mages).
3. The Sirian explosion damages units around it when it dies.

## Acceptance checks

- [x] Simulation tests that failed first for each ability.
- [x] Buttons and keys covered in `game/economy_test.gd`.
- [ ] `game/verify.sh` passes (done) and the effects are visible on screen (not checked: no display).

## Implementer report

Claude, 2026-12-17 (manual session, no independent reviewer ran).

- Decision on mana: yes. With Drain Mana and the Black Mage's 5 mana per
  kill, a pool is needed. Every mage holds up to 40 mana, starts full and
  regains one per (compressed) second; kept in eighths on `Entity::mana8`.
  The pool size and the full start are guesses. Heal Group now costs its 15
  mana instead of the T088 cooldown (`cast_ready` removed).
- `simulation/human_spells.hpp`: spells at normal strength from spells.json.
  Heal Group (White, 15, +50 allies in 600), Ring of Fire (Red, 30, 60 to
  enemy units in 450 = 6 tiles), Resist Fire (Red, 7, allies in 600 ignore
  fire for 60 s), Hand of Ice (Black, 10, 20 to enemies in 600), Drain Mana
  (Black, 12, enemy casters in 600 lose all mana). The command radius is taken
  as 600 (T088). Spell damage ignores armour (a guess); Resist Fire also
  stops fire blows and fire missiles. Cure is left out: no disease or poison.
- `World::cast(id, code, team)`: nothing is spent when the spell would do
  nothing. Damage lands with the next tick's blows and shows as fire or magic
  missiles from the caster. Black Mages gain 5 mana when their blow or spell
  kills an enemy unit.
- Sirian: when it dies it deals 100 to every unit within 300 (both guesses),
  friend or foe; the blast can kill and chain. Shown as fire missiles.
- Red AI: idle White Mages heal (both teams, as before); red Red Mages cast
  Ring of Fire on two or more enemies in reach; red Black Mages drain an
  enemy caster with 10+ mana, or cast Hand of Ice on two or more enemies.
- Keys: Q casts the first spell of every selected mage (Heal Group, Ring of
  Fire, Hand of Ice), Z the second (Resist Fire, Drain Mana). Q and Z are
  research or trade keys only with a building selected, so they do not
  clash. Buttons show the spell, its cost and the selection's mana.
- Bridge: `cast(ids, slot)` returns the names cast, `spells()`, `mana(id)`.
- Tests: `simulation/spell_test.cpp` (pool and regeneration, each spell,
  Resist Fire against spell and missiles, kill mana, Sirian blast chain, red
  casting), `ability_test.cpp` updated for mana, `exercise_spells` in
  `game/economy_test.gd` (all four new spells by key and by button).
- Not checked on screen: Godot screenshots come out blank in this session.

## Review
