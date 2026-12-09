---
id: T018
title: Hub shell, Home, Race and Unit pages, feedback inbox
status: todo
implementer: codex
reviewer: claude
branch: codex/T018-hub-shell-race-unit
depends_on: [T017]
area: [hub]
scope: [hub/public/pages/{home,race,unit,feedback}.js, hub/public/components/{nav,model-panel}.js, hub/public/{index.html,style.css,viewer.js}, hub/server/index.js, hub/e2e/**]
validation: [unit, e2e]
critics: [critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Hub restructure step T0d from `agents/proposals/hub-structure.md`
(section 7, owner answers in 8.1). Read sections 3-6 of the proposal for
routes, page contents and data shapes.

Shell, Home, Race, Unit and the inbox:
- nav groups with counts and a phone Menu;
- Home with "What moved";
- Race and Unit pages;
- Model panel (lazy, Expand, view presets, keyboard, clip check, WebGL fallback);
- feedback inbox (moved here, F20);
- 307 redirects for all old URLs.

## Scope

`hub/public/pages/{home,race,unit,feedback}.js`, `hub/public/components/{nav,model-panel}.js`, `hub/public/{index.html,style.css,viewer.js}`, `hub/server/index.js` (routes), `hub/e2e/**`

## Acceptance checks (tests first)

Each old URL redirects. A fixture `.glb` shows and a missing clip is named in text. Expand opens, Esc closes, focus returns. Without WebGL the thumbnail shows. A comment on `stats.armor.fire` is created. Menu toggles `aria-expanded`. The inbox lists the fixture comment and an orphan.

E2E rules: locators by role and label, named landmarks; no waits on CSS
classes or timers; at 360x640 each new page has `scrollWidth <= clientWidth`.
`npm test` and `npm run test:e2e` green. Files stay UTF-8.
