---
id: T018
title: Hub shell, Home, Race and Unit pages, feedback inbox
status: todo
implementer: codex
reviewer: claude
branch: codex/T018-hub-shell-race-unit
depends_on: [T017]
area: [hub]
scope: [hub/public/**, hub/README.md, hub/test/**, hub/public/pages/{home,race,unit,feedback}.js, hub/public/components/{nav,model-panel}.js, hub/public/{index.html,style.css,viewer.js}, hub/server/index.js, hub/e2e/**]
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

## From the T015 review (do first: later pages build on the router)

- `matchRoute` returns named params (named groups or fixed slots), not a
  list whose positions shift with optional groups; update the pages.
- Test: every route id has `pages/<id>.js` with the expected export.
- Move `unitUrl`/`modelUrl` to a shared `public/urls.js`; pages import
  only components and shared modules. Move the legacy `initTasks` to
  `pages/legacy-tasks.js`.
- Route patterns in a DOM-free `public/routes.js`, imported by the server
  and `router.js`; the server checks `/tasks` and `/knowledge` through it.
  Tighten `legacy-tasks` to `T\d+`. Only recurse into directories named
  `[a-z0-9-]+` when listing modules.
- Focus moves to the h1 only when the URL has a `#anchor`; e2e presses
  Tab from the top and reaches the skip link. Retry keeps focus in the
  panel.
- Unknown page URLs that accept HTML get the shell with 404 and the
  client "Page not found" page (e2e checks heading and status).
- Nav links to the new sections with `aria-current`; Tasks is current on
  `/production/tasks`. Stub pages use `heading()` (Comment button).
- Every e2e `page.goto` in `newPages` checks 200. `asyncPanel` is the
  required pattern for panels.
- `hub/README.md`: adding a page = route in `routes.js` + `pages/<id>.js`;
  the module list is built at startup, so restart the service.

