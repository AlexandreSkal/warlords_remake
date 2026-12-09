---
id: T019
title: Building page with levels and race tech tree
status: todo
implementer: codex
reviewer: claude
branch: codex/T019-hub-building-tech-tree
depends_on: [T018]
area: [hub]
scope: [hub/server/schema/**, hub/public/pages/{building,tech-tree}.js, hub/server/tech-tree.js, hub/test/**, hub/e2e/**]
validation: [unit, e2e]
critics: [critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Hub restructure step T0e from `agents/proposals/hub-structure.md`
(section 7, owner answers in 8.1). Read sections 3-6 of the proposal for
routes, page contents and data shapes.

Building page (level tablist, animations per level) + tech tree (graph, phone list, hero-level and research nodes).

## Scope

`hub/public/pages/{building,tech-tree}.js`, `hub/server/tech-tree.js`, `hub/test/**`, `hub/e2e/**`

## Acceptance checks (tests first)

Tree builder from fixtures, including unresolved requirements and derived tier. Arrow keys change level. A comment on `levels.1.cost.gold`.

E2E rules: locators by role and label, named landmarks; no waits on CSS
classes or timers; at 360x640 each new page has `scrollWidth <= clientWidth`.
`npm test` and `npm run test:e2e` green. Files stay UTF-8.

## Owner decisions

- Q13: shared buildings show under every race that lists them, with a "Shared" label, and in the race tech tree.

## From the T016 review (tier rules, decide and test before showing tier)

- A `research:<id>` gate raises the tier to the level of the building
  that holds that research.
- Visiting `X@N` also follows the `requires` of the lower levels of X.
- `vsTag` tags also come from `races/*/hero.json`.
- A non-draft unit needs at least one cost above 0.
- A shared building's own duplicate research id is reported once, not
  once per race; symlinks under `content/` give a warning.
- Add `hub/server/schema/**` and `hub/test/**` to this task's scope for
  these changes.
