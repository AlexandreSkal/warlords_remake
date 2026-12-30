---
id: T662
title: The spells of the mages of the Humans
status: review
implementer: claude
reviewer: claude
branch: claude/T662-human-mage-spells
depends_on: [T639, T656]
area: [gameplay, art, data]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/**, unreal/scripts/**, content/effects/**, content/mechanics/**, content/mechanics-map/magic.json, unreal/NOTES.md, reverse-engineering/notes/**, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at "Spells of the mages of the Humans" at /game/effects, and say whether Cure may end fear until poison exists
---

## Goal

Owner, 2026-12-30: "aprovado, pode seguir para os magos dos humanos". Two spells for each mage, rules and effects together, proposed after T657.
Taste of the owner so far: natural, a spell begins at the caster and goes to its target, missiles strike the first in the way.

## Requirements

1. White: Heal Group (40 mana, 100 hits, 8 cells), Cure (30). Red: Ring of Fire (40, 120 fire damage, 6 cells), Resist Fire (30, 2 minutes).
   Black: Hand of Ice (20, 30 damage, 8 cells), Drain Mana (20, takes 50, 10 cells), and 5 mana for each unit he kills.
2. They cast by hand (button and key) and by themselves with the Magic attitude, as in WBC2.
3. A spell with nobody to work on is not cast and costs nothing.

## Acceptance checks

- [x] `Combat.MageSpells`, seen failing first. `Effects.Spells`, `Hud.Screen.Mages` (each spell by key and by click) and the cards in `Hud.Stances`.
- [x] Films of the six spells.

## Implementer report

- Ours, not WBC2's: Ring of Fire runs outwards at 9 cells a second and hurts whom it passes, units only. Hand of Ice is a shard for each enemy, which
  strikes the first on its way; its damage counts as magic, the type in WBC2 was not read. Whether the ring of WBC2 hurts buildings was not read either.
- Cure has nothing to cure: the match has no poison or disease. Until then it ends terror, awe and chaos and keeps them away for 30 s.
- By themselves they do not throw the dice of WBC2 (Cure 1 in 8, Hand of Ice 1 in 3), count heads and not points of hits, and a mage under Resist Fire does not
  cast it again.
- Drain Mana gives the Black Mage nothing, as in WBC2.

## Review

No independent critic ran.
