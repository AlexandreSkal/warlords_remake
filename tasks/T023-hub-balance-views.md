---
id: T023
title: Balance views
status: todo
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
