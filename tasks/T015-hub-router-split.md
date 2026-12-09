---
id: T015
title: Split app.js into router, page modules and shared components
status: todo
implementer: codex
reviewer: claude
branch: codex/T015-hub-router-split
depends_on: [T005, T008, T014, T028, T029]   # same app.js
area: [hub]
scope: [hub/public/**, hub/test/**, hub/e2e/**]
validation: [unit, e2e]
critics: [critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Hub restructure step T0a from `agents/proposals/hub-structure.md`
(section 7, owner answers in 8.1). Read sections 3-6 of the proposal for
routes, page contents and data shapes.

Split `app.js` into a router + page modules + shared components: panel with its own states, breadcrumb, comment button with labels, focus handling, skip link. Stub pages with empty states for every new route, so later tasks touch only their own module.

## Scope

`hub/public/**`, `hub/test/**`, `hub/e2e/**`

## Acceptance checks (tests first)

Router: every old and new route → a page id. Current e2e green. A failing panel API leaves the rest of the page rendered.

E2E rules: locators by role and label, named landmarks; no waits on CSS
classes or timers; at 360x640 each new page has `scrollWidth <= clientWidth`.
`npm test` and `npm run test:e2e` green. Files stay UTF-8.
