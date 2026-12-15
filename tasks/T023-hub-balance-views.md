---
id: T023
title: Balance views
status: retired
implementer: codex
reviewer: claude
branch: codex/T023-hub-balance-views
depends_on: [T020, T022, T026]
area: [hub]
scope: [hub/public/components/{matrix,power-curve,counter-coverage,hero-vs-army}.js, hub/server/models/balance.js, hub/test/**, hub/e2e/**]
validation: [unit, e2e]
critics: [critic-ui, critic-gameplay]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Hub restructure step T0i from `agents/proposals/hub-structure.md`
(section 7, owner answers in 8.1). Read sections 3-6 of the proposal for
routes, page contents and data shapes.

**Balance views** (new, gameplay 1 and 6):
- effective damage matrix (DPS per cost) on `/systems/combat`;
- cost/power curve on `/races`;
- counter coverage on race pages;
- "Effective against" on unit pages;
- hero vs army table with target bands from decisions;
- text status for each.

## Scope

`hub/public/components/{matrix,power-curve,counter-coverage,hero-vs-army}.js`, `hub/server/models/balance.js`, `hub/test/**`, `hub/e2e/**`

## Acceptance checks (tests first)

`balance.js` on fixtures: matrix values, a race with no answer to a tag gets flagged, hero power outside the band is flagged. The phone view of the matrix scrolls inside its box.

E2E rules: locators by role and label, named landmarks; no waits on CSS
classes or timers; at 360x640 each new page has `scrollWidth <= clientWidth`.
`npm test` and `npm run test:e2e` green. Files stay UTF-8.

## Prerequisites from the T022 review (do first, with tests)

- Minimum damage: decide and document whether the floor applies per hit
  (expected value over min..max) or to the average; `combat-model.js`
  comment and code agree.
- Tag bonuses: add an attacker-side condition (`{attackerTag, vsTag,
  multiplier}`) and decide how a global and a unit bonus on the same tag
  combine (no silent x9); test both.
- Fixed-number tests for the `percentage` and `flat` armor models and a
  `RangeError` for an unknown model; one rule for negative armor.
- `combat.json` without `armorCurve` or `hitChance` gives a validation
  error, not a TypeError; a damage type not in `damageTypes` warns.
- `xpForLevel` and spell mastery reject levels below 1 (`RangeError`).
- Comment in the models: these are expected values for Hub analysis, not
  the lockstep sim formula (float vs fixed-point is still an open
  question in `simulation-architecture.md`).
- `combatOutcome` gives damage per hit; the DPS-per-cost matrix adds
  attack interval and cost itself.
- Add `hub/server/models/**` and `hub/server/schema/**` to the scope.

## Retired (2026-12-14)

Owner asked to retire open tasks and prioritise the Hub and Game structure
redesign (T040-T045). Reason: Balance views are out of scope until the Game structure is redesigned (T040-T045).
