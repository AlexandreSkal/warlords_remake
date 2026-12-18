---
id: T100
title: Seed Balance, Mechanics and Attributes from WBC2
status: done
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

- [x] Test: seeding script output validates; Knight has hits 150, damage 30.
- [x] Test: a rule with an unknown mechanic id is rejected.
- [x] e2e: edit a Knight value in the table and see it on the Knight page.

## Implementer report

Claude, 2026-12-18, branch `claude/T100-balance-content` (4 commits).

What was built:
- Validator (`hub/public/editable.js`): `mechanicCatalog()` and a
  `catalog` option. Rule mechanics and attribute `mechanics` must exist;
  rule `params` keys must be declared by the mechanic. Used by the save
  route, the CLI and the folder report. Formats (still v1, no files
  existed): sheets gain `races`, `tags`, `stats.view` (WBC2 class enum),
  `stats.buildTime`, `stats.armyPoints`, rule `note`; mechanics gain
  `category`, parameter `default`, `tables`; attributes gain `formula`.
- `GET /api/balance`: sheets, mechanics and attributes with sha256.
- `reverse-engineering/scripts/seed_balance.py` (+ `test_seed_balance.py`):
  144 sheets from `units-merged.json`; game-record stats, manual view,
  build time, army points and type tags; rules for Humans and Daemons
  units (and the shared Archon, Daemon, Dragon, Harpy, Catapult) from the
  manual's special abilities: 15 units, 35 rules. Keeps existing sheets
  unless `--force`. Duplicate name Knight: `knight` (AHDX) and
  `knight-ahjx`. Units in all 12 races are `common`, none `neutral`.
- `content/mechanics/` 25 rule types (12 implemented, 4 accepted, 9
  proposed) with WBC2 appendix tables (melee, missile, armor, morale,
  command, conversion, weather, race bonuses, training, merchant,
  magery). Implemented means the simulation does it today, hard-coded per
  role; each note says what is and is not modelled.
- `content/attributes/` 33: 10 hero skills (`<name>-skill`), STR DEX INT
  CHA, 9 unit stats, 5 armor and 5 damage types, each linked to mechanics.
- UI: Balance table (race filter, sortable headers with `aria-sort`,
  in-cell number and damage-type editing, 409 keeps the value and offers
  "Reload <unit>"); Balance sheet panel on unit pages (stats link to
  attributes, rules link to mechanics, Add rule with parameter defaults,
  Remove); Mechanics index grouped by category under the Combat, Economy,
  Progression overviews, which also list their catalog entries;
  `/mechanics/<id>` and `/attributes/<id>` pages. Guide `sections` moved
  from `/systems/` to `/mechanics/` (old paths still match).

Test evidence (red first, then green):
- `editable-content.test.js`: failed (missing `mechanicCatalog` export),
  then 11/11. `editable-cli.test.js` and `content-save.test.js`: 3 new
  tests failed (no catalog check, no `/api/balance`), then passed.
- `balance.spec.js`: failed at the Balance table, then 5/5.
- `test_seed_balance.py`: 11 tests (4 compare committed mechanic tables
  with the manual; they skip without `extracted/` and passed with it).
- Final: `npm test` 151/151; `npm run test:e2e` 130/130;
  `python3 -m unittest` 47 OK (12 skipped without extracted data).

Decisions and gaps for the owner:
- View stays a WBC2 class (short..extreme): the records are not decoded
  for view, so no number was invented.
- Tags `good` and `evil` (Archon, Daemon multipliers) are on no unit yet;
  the owner decides which races or units they cover.
- No values invented: conversion radius, poison, death explosion, devour
  souls and summon have parameters without defaults.
- Hydra and Daemon Queen have no rules: only unverified candidates for
  Salamander and Succubus (noted on the sheets).
- Saving a mechanic that drops a parameter still used by a sheet is not
  blocked at save time; the folder report (`npm run validate-content`)
  shows it.
- Outside the listed scope: `content/AGENTS.md` (rule reference note),
  `content/knowledge/*.md` (section paths), `hub/README.md`,
  `reverse-engineering/README.md` (seed command).
- Mechanic and attribute JSON were generated once by a scratch script
  from the manual text and are now hand-edited content; the tables are
  checked against the manual by the Python test.

## Review

Claude coordinator review: unit 151/151, e2e 130/130, Python unittest OK rerun on pc-gamer. Merged. No independent reviewer ran.
