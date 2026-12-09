---
id: T025
title: Production section: tasks, Update status, playtests, assets
status: todo
implementer: codex
reviewer: claude
branch: codex/T025-hub-production
depends_on: [T018, T011, T030]   # T030 edits index.js
area: [hub]
scope: [hub/public/pages/{tasks,playtests,assets}.js, hub/server/{assets,update-status}.js, hub/server/index.js, hub/server/update-hook.js, hub/test/**, hub/e2e/**]
validation: [unit, e2e]
critics: [critic-ui, critic-security]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Hub restructure step T0k from `agents/proposals/hub-structure.md`
(section 7, owner answers in 8.1). Read sections 3-6 of the proposal for
routes, page contents and data shapes.

Production: tasks moved under `/production/tasks`, `/api/update/status` and Update states (409, 429 with Retry-After, timeout, deferred), playtests, asset library.

## Scope

`hub/public/pages/{tasks,playtests,assets}.js`, `hub/server/{assets,update-status}.js`, `hub/server/index.js` (routes), `hub/server/update-hook.js` (status export only), `hub/test/**`, `hub/e2e/**`

## Acceptance checks (tests first)

Status for each state with the fake launcher. The asset scan finds fixture binaries with their owner and clips. `/production` redirects to tasks. Log contents are never served.

E2E rules: locators by role and label, named landmarks; no waits on CSS
classes or timers; at 360x640 each new page has `scrollWidth <= clientWidth`.
`npm test` and `npm run test:e2e` green. Files stay UTF-8.
