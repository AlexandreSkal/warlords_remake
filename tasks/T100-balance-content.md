---
id: T100
title: Seed Balance, Mechanics and Attributes from WBC2
status: todo
implementer: claude
reviewer: claude
branch: claude/T100-balance-content
depends_on: [T099]
area: [hub, data]
scope: [content/balance/**, content/mechanics/**, content/attributes/**, hub/public/**, hub/server/**, hub/test/**, hub/e2e/**, reverse-engineering/scripts/**]
validation: [unit, e2e]
critics: [critic-data, critic-gameplay, critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-18 (Claude session, refined with the owner in Q1-Q24). The Hub becomes the place to balance units: each unit has a sheet with its
stats and rules; rules come from a catalog of mechanics and attributes that
explain what each one does.

## Context

- `reverse-engineering/extracted/units-merged.json`: 144 units with hits,
  combat, speed, damage, damage type, five armors, costs, special abilities.
- `hero-skills.json`: Combat, Health, Speed, Magery, Command, Morale,
  Resistance, Training, Conversion, Merchant (formulas and descriptions).
- Manual appendix (`extracted/manuals-text/Battlecry_II_Appendix/`): Command,
  Morale, Conversion, Melee_Combat, Missile_Combat, Armor, Race_Bonuses,
  Weather_Effects (day/night and rain by race), Levels, Training.
- Extracted data stays out of git: write a seeding script; commit the
  resulting design files (WBC2 values are the allowed baseline).

## Requirements

1. Attributes: the 10 hero skills, the 4 stats (STR, DEX, INT, CHA), hits,
   damage, speed, view, armor types and damage types. Each says what it
   affects and links to the mechanics that use it.
2. Mechanics (catalog of rule types the simulation will understand):
   conversion (radius grows with Command; hero, Palace, generals and mages
   that convert), morale aura (radius, stat, bonus; e.g. Knight Lord +1
   Morale), damage multiplier vs race or unit tag, allowed targets
   (ground, air, buildings), day/night and weather combat modifiers by race,
   race bonuses, melee and missile hit tables, armor, high ground, slope
   speed, building grid, HP bar visibility. Keep the Combat, Economy and
   Progression content from T098.
3. Balance: one sheet per unit, seeded for all 144 WBC2 units; rules filled
   first for Humans and Daemons. A sortable table filtered by race with
   in-cell editing; the unit page shows the full sheet with its rules.
4. Every rule on a unit references a catalog id; unknown ids fail validation.

## Acceptance checks

- [ ] Test: seeding script output validates; Knight has hits 150, damage 30.
- [ ] Test: a rule with an unknown mechanic id is rejected.
- [ ] e2e: edit a Knight value in the table and see it on the Knight page.

## Implementer report

## Review
