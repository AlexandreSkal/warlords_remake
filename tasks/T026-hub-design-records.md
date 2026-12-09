---
id: T026
title: Design records: vision, decisions, change history
status: todo
implementer: codex
reviewer: claude
branch: codex/T026-hub-design-records
depends_on: [T022]
area: [hub]
scope: [hub/public/pages/{vision,decisions}.js, hub/public/components/changes.js, hub/server/{decisions,history}.js, hub/server/index.js, hub/test/**, hub/e2e/**]
validation: [unit, e2e]
critics: [critic-ui, critic-security, critic-gameplay]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Hub restructure step T0l from `agents/proposals/hub-structure.md`
(section 7, owner answers in 8.1). Read sections 3-6 of the proposal for
routes, page contents and data shapes.

Design records: vision, decisions, open-question badges on knowledge pages, and the Changes tab (`git log --follow` run with fixed arguments and a validated path).

## Scope

`hub/public/pages/{vision,decisions}.js`, `hub/public/components/changes.js`, `hub/server/{decisions,history}.js`, `hub/server/index.js` (routes), `hub/test/**`, `hub/e2e/**`

## Acceptance checks (tests first)

A decision links to its knowledge question and the badge turns "decided". The history of a fixture repo lists commits. A path outside `content/` is rejected.

E2E rules: locators by role and label, named landmarks; no waits on CSS
classes or timers; at 360x640 each new page has `scrollWidth <= clientWidth`.
`npm test` and `npm run test:e2e` green. Files stay UTF-8.

## From the T020 review

- The Changes (history) panel also appears on every hero and magic detail
  page (ten page types).

