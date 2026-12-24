---
id: T266
title: The skills of the hero come from his attributes
status: done
implementer: claude
reviewer: claude
branch: claude/T266-hero-attributes
depends_on: [T252, T261]
area: [gameplay, data, hub]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/**, content/**, hub/**, tasks/**, PROGRESS.md]
validation: [unit, e2e]
critics: [critic-gameplay, critic-architecture]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-24: the hero gets his numbers from Strength, Dexterity,
Intelligence and Charisma, not from fixed values. He stays at level 1, so the
Dwarf must come out exactly as today. Balance can change it later.

## Requirements

1. A hero sheet has `attributes`; `content/mechanics/hero-skills.json` says what
   makes each skill, the hits and the damage. No formula number in code.
2. Everything that read a fixed skill reads the hero's: morale, command radius,
   army limit, conversion, recovery. The fixed parameters go.
3. The Dwarf: 300 hits, Combat 12, damage 23, Speed 8, all ten skills as in WBC2.

## Implementer report

- `FWarCatalog::WorkOutHero` makes the skills, hits, Combat, damage and Speed
  when the sheets are read; a later level up can call it again.
- Readers: `UWarBuildings` (army limit), `UWarEconomy` (radius and time of a
  conversion, generals), `UWarCombat` (morale, its radius and time, recovery).
- All eight hero sheets got the attributes of their race from the WBC2 reference
  card. Only the Dwarf is in a match; the stats on the other sheets are still
  the placeholders that only the Godot prototype reads.
- Training, Merchant, Magery and Resistance are worked out but nothing uses
  them. Points, abilities, classes and items add nothing yet.
- 66 tests of Warlords.Game pass, two of them new (`Base.Hero`,
  `Economy.ConvertSkill`); the old tests of the Dwarf did not change.

## Review

Self-reviewed. No independent reviewer ran and no match was played by hand.
