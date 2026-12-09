---
id: T021
title: World conquest map, regions and neutrals
status: todo
implementer: codex
reviewer: claude
branch: codex/T021-hub-world-map
depends_on: [T018]
area: [hub]
scope: [hub/public/pages/{world,map,campaign,neutral}.js, hub/e2e/**]
validation: [unit, e2e]
critics: [critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Hub restructure step T0g from `agents/proposals/hub-structure.md`
(section 7, owner answers in 8.1). Read sections 3-6 of the proposal for
routes, page contents and data shapes.

World, maps, campaign, neutral units and objects.

## Scope

`hub/public/pages/{world,map,campaign,neutral}.js`, `hub/e2e/**`

## Acceptance checks (tests first)

A map lists its neutral objects, campaign region links work, a reserved id is rejected (via T0b).

E2E rules: locators by role and label, named landmarks; no waits on CSS
classes or timers; at 360x640 each new page has `scrollWidth <= clientWidth`.
`npm test` and `npm run test:e2e` green. Files stay UTF-8.

## Owner decisions (Q6, replaces the campaign page)

World map page: regions, adjacency, home region per race, benefit per region, victory rule (control every region). Region page links its battle map. Neutral units and objects as in 5.10.

## From the T017 review

- Region buttons name the region ("Comment on <region> description",
  "... map"); a world with no regions shows "No regions yet."; map names
  link to the map page.
- Migration nits (`hub/scripts/migrate-content.js`): a legacy field
  `maps.<n>` maps to `regions.<prefix+n>.map`; with several maps, region
  names include the map name; the interrupted-run checkpoint lives at the
  content root, not in `world/`.
- e2e fixture: the unresolved comment's `legacy` equals its target.
- `components/page.js`: rename `legacyPath` to `alternateTarget`.
- Add `hub/scripts/**`, `hub/public/components/**` and `hub/test/**` to
  this task's scope.

