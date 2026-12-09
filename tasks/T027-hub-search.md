---
id: T027
title: Hub search
status: todo
implementer: codex
reviewer: claude
branch: codex/T027-hub-search
depends_on: [T018, T024]
area: [hub]
scope: [hub/public/components/search.js, hub/server/search-index.js, hub/server/index.js, hub/test/**, hub/e2e/**]
validation: [unit, e2e]
critics: [critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Hub restructure step T0m from `agents/proposals/hub-structure.md`
(section 7, owner answers in 8.1). Read sections 3-6 of the proposal for
routes, page contents and data shapes.

Search (F1): a client index of entities, reference rows, guide pages and tasks; results grouped by type; ARIA combobox; `/` shortcut; "No results". Until this task merges, the header has no search field.

## Scope

`hub/public/components/search.js`, `hub/server/search-index.js`, `hub/server/index.js` (route), `hub/test/**`, `hub/e2e/**`

## Acceptance checks (tests first)

Index from fixtures. Keyboard-only flow: `/` → type → arrows → Enter opens the page. No results message.

E2E rules: locators by role and label, named landmarks; no waits on CSS
classes or timers; at 360x640 each new page has `scrollWidth <= clientWidth`.
`npm test` and `npm run test:e2e` green. Files stay UTF-8.
