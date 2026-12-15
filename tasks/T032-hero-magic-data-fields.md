---
id: T032
title: Hero, item and spell data fields for comparison
status: retired
implementer: codex
reviewer: codex
branch: codex/T032-hero-magic-data-fields
depends_on: [T022, T031]
area: [hub, gameplay]
scope: [hub/server/schema/**, hub/public/pages/{heroes,hero-class,ability,skill,item,spell,school}.js, hub/test/**, hub/e2e/**]
validation: [unit, e2e]
critics: [critic-gameplay, critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Let abilities, skills, items and spells be compared with each other and
with units (critic-gameplay, T020 review).

## Requirements

1. Optional `cooldown`, `target`, `range`, `duration` on abilities,
   skills and spells; spells also `effectKind` and a link back to the
   school.
2. Items: `slot` and `bonuses`; `cost` as `{resource: n}` like units.
3. Ability `owner` is a class or race id, validated and rendered as a
   link (not free text).
4. Allowed races of a class come from `race.heroClasses` (Q1); a class
   that also lists `races` and disagrees shows the mismatch in text.
5. `/heroes` groups classes under each profession.
6. Fixtures for: unresolved ability or school link, a school with no
   spells, missing `systems/magic.json` or `progression.json`, a class
   whose races come only from `race.json`, an item with slot and effect.

## Validation

`cd hub && npm test && npm run test:e2e && npm run validate-content`.

## Retired (2026-12-14)

Owner asked to retire open tasks and prioritise the Hub and Game structure
redesign (T040-T045). Reason: Heroes and Magic leave the Game navigation for now (owner, 2026-12-14).
