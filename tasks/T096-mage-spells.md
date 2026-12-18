---
id: T096
title: Remaining Human spells and the Sirian explosion
status: todo
implementer: claude
reviewer: codex
branch: claude/T096-mage-spells
depends_on: [T088]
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

- [ ] Simulation tests that failed first for each ability.
- [ ] Buttons and keys covered in `game/economy_test.gd`.
- [ ] `game/verify.sh` passes and the effects are visible on screen.

## Implementer report

## Review
