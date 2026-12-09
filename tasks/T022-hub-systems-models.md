---
id: T022
title: Systems pages and model functions
status: todo
implementer: codex
reviewer: claude
branch: codex/T022-hub-systems-models
depends_on: [T018]
area: [hub]
scope: [hub/server/models/**, hub/public/pages/{systems,system}.js, hub/public/components/design-notes.js, hub/server/files.js, hub/test/**, hub/e2e/**]
validation: [unit, e2e]
critics: [critic-ui, critic-gameplay]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Hub restructure step T0h from `agents/proposals/hub-structure.md`
(section 7, owner answers in 8.1). Read sections 3-6 of the proposal for
routes, page contents and data shapes.

Systems pages + **model functions** `combat-model.js`, `progression-model.js`, `spell-model.js` + knowledge `sections` links. Claude adds `sections` to `content/knowledge/*.md` in its own commit.

## Scope

`hub/server/models/**`, `hub/public/pages/{systems,system}.js`, `hub/public/components/design-notes.js`, `hub/server/files.js` (knowledge field), `hub/test/**`, `hub/e2e/**`

## Acceptance checks (tests first)

Combat model: fixed fixtures (armor curve, min damage, tag bonus ×3, hit chance) give the expected numbers. XP curve: known points. Each system page renders its fields.

E2E rules: locators by role and label, named landmarks; no waits on CSS
classes or timers; at 360x640 each new page has `scrollWidth <= clientWidth`.
`npm test` and `npm run test:e2e` green. Files stay UTF-8.
