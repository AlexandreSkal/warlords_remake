---
id: T024
title: WBC2 reference panel and pairings
status: todo
implementer: codex
reviewer: claude
branch: codex/T024-hub-reference-panel
depends_on: [T018, T002]
area: [hub]
scope: [hub/public/components/reference-panel.js, hub/public/pages/reference*.js, hub/server/comparisons.js, hub/server/index.js, reverse-engineering/comparisons.json, hub/test/**, hub/e2e/**]
validation: [unit, e2e]
critics: [critic-ui, critic-data]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Hub restructure step T0j from `agents/proposals/hub-structure.md`
(section 7, owner answers in 8.1). Read sections 3-6 of the proposal for
routes, page contents and data shapes.

Reference panel + `comparisons.json` + pairing UI + library on stable keys + "This record moved" + `tech-tree`/`combat` rendering + neutral Δ.

## Scope

`hub/public/components/reference-panel.js`, `hub/public/pages/reference*.js`, `hub/server/comparisons.js`, `hub/server/index.js` (routes), `reverse-engineering/comparisons.json`, `hub/test/**`, `hub/e2e/**`

## Acceptance checks (tests first)

Pairing writes never touch `content/`. An orphaned pairing shows its message. URL `/reference/units/<n>` redirects or shows "moved". A pairing survives reload.

E2E rules: locators by role and label, named landmarks; no waits on CSS
classes or timers; at 360x640 each new page has `scrollWidth <= clientWidth`.
`npm test` and `npm run test:e2e` green. Files stay UTF-8.

## From the T029 review

- e2e: a building present in the catalog without sounds shows "No sound
  found."; end that text with a period like "Could not load sounds.".
- `build_sounds.py`: archive entries with invalid names are listed under
  `unmatched.rejected` and printed as `[sounds] skipped <name>`; test it.
- `sounds.json` cache keyed by `mtimeMs` and `size`; a corrupt catalog
  gives 404 from the sound route (test it).
- Unit page: manual group section titled "Manual: <group>"; the Sounds
  group uses `aria-labelledby` instead of a duplicate `aria-label`.
- Add `reverse-engineering/scripts/build_sounds.py`,
  `reverse-engineering/scripts/test_sounds.py`, `hub/server/files.js` and
  `hub/public/**` to this task's scope for these changes.

