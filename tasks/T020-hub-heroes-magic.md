---
id: T020
title: Heroes and Magic pages
status: todo
implementer: codex
reviewer: claude
branch: codex/T020-hub-heroes-magic
depends_on: [T018]
area: [hub]
scope: [hub/public/pages/{heroes,profession,hero-class,race-hero,ability,skill,item,magic,school,spell}.js, hub/e2e/**]
validation: [unit, e2e]
critics: [critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Hub restructure step T0f from `agents/proposals/hub-structure.md`
(section 7, owner answers in 8.1). Read sections 3-6 of the proposal for
routes, page contents and data shapes.

Heroes (rules, professions, classes, race hero, abilities, skills, items) + Magic (rules, schools, spells). Race hero has the Model panel.

## Scope

`hub/public/pages/{heroes,profession,hero-class,race-hero,ability,skill,item,magic,school,spell}.js`, `hub/e2e/**`

## Acceptance checks (tests first)

E2E per page type. Empty states name the path and task.

E2E rules: locators by role and label, named landmarks; no waits on CSS
classes or timers; at 360x640 each new page has `scrollWidth <= clientWidth`.
`npm test` and `npm run test:e2e` green. Files stay UTF-8.
