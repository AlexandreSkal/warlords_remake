---
id: T018
title: Hub shell, Home, Race and Unit pages, feedback inbox
status: done
implementer: codex
reviewer: claude
branch: codex/T018-hub-shell-race-unit
depends_on: [T017]
area: [hub]
scope: [hub/public/**, hub/README.md, hub/test/**, hub/public/pages/{home,race,unit,feedback}.js, hub/public/components/{nav,model-panel}.js, hub/public/{index.html,style.css,viewer.js}, hub/server/index.js, hub/e2e/**]
validation: [unit, e2e]
critics: [critic-ui]
max_attempts: 2
attempts: 1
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

## Implementer report

### Changed files

- `hub/public/routes.js`, `router.js`, `bootstrap.js`, and `urls.js`: shared
  route patterns, named parameters, and module dispatch.
- `hub/public/index.html`, `style.css`, `viewer.js`, and
  `components/{nav,model-panel,entity,navigation,page,empty-page,panel}.js`:
  grouped navigation with counts, phone Menu, focus behavior, reusable
  entity sections, and the lazy GLB viewer.
- `hub/public/pages/{home,races,race,unit,feedback,assets}.js`:
  Home dashboard, race directory and roster, unit details and nested
  feedback, read-only inbox, and a destination for old model lists.
- `hub/public/pages/{design,guide,knowledge,levels,models,world,tasks,legacy-tasks,legacy-races,legacy-race,legacy-unit,reference,reference-record}.js`
  and the supporting components retain the existing task board, knowledge,
  world, and reference behavior at their canonical destinations.
- `hub/server/index.js` and `hub/README.md`: 307 redirects, HTML 404s,
  module discovery, entity/inbox data, and page registration instructions.
- `hub/test/{router,knowledge,tasks}.test.js` and
  `hub/e2e/{shell,entity-pages,router,content-layout,navigation,reference,tasks}.spec.js`:
  regression and acceptance coverage. Fixtures under `hub/e2e/fixtures/content/`
  include a single-triangle GLB, a thumbnail, a nested armor value, an open
  decision, and an orphaned comment.

### Failing test output

```text
> node --test hub/test/router.test.js
✖ route parameters preserve IDs and the reference index
  actual: [ 'rangers', 'scout' ]
  expected: { race: 'rangers', unit: 'scout' }
✖ every route has a page module with a default renderer
  AssertionError [ERR_ASSERTION]: home
tests 6 | pass 4 | fail 2
```

Playwright failed for the expected missing behavior before each corresponding
implementation. Selected output:

```text
Locator: getByRole('main').getByRole('button', { name: 'Comment on Building' })
Expected: visible
Error: element(s) not found

Locator: getByRole('button', { name: 'Menu', exact: true })
Expected: "false"
Error: element(s) not found

Error: /design
Expected: 307
Received: 200

Locator: getByRole('main').getByRole('heading', { name: 'Rangers', level: 1 })
Expected: visible
Error: element(s) not found

Locator: getByRole('region', { name: 'Model' })
Expected: focused
Error: element(s) not found

Locator: getByRole('region', { name: 'Model' }).getByText(/WebGL unavailable/)
Expected: visible
Error: element(s) not found

Locator: getByRole('main').getByRole('region', { name: 'Design status' }).getByRole('link', { name: 'Scout · missing: death' })
Expected: visible
Error: element(s) not found
```

### Passing test output

```text
> npm test
tests 68 | pass 66 | fail 0 | skipped 2

> npm run test:e2e
1 skipped
40 passed (26.3s)

> npm run validate-content
{ "errors": [], "warnings": [], "validatedFiles": 10 }
```

The skips are the existing symlink cases that the Windows environment cannot
create. Model and reference behavior used fixtures. The extracted WBC2 data
and game files were absent from this machine.

### Blockers and open questions

- The sandbox refused to create the worktree's Git index lock
  (`fatal: Unable to create '…/worktrees/warlords-T018/index.lock': Permission denied`).
  Implementation, fixtures, and this report are in the current worktree.
- Counter coverage and Effective against await the combat model and balance
  views in T022/T023. Persistent WBC2 pairings remain in T024. Reference indexes
  without an unambiguous stable key use their compatible record or moved page.
- The inbox's Next Update marker mirrors the existing Update hook's
  oldest-first selection and 20-comment limit.

Reviewer (Claude), 2026-12-09: **approve**. pc-gamer: npm test 68/68, e2e
41/41 x3. Real content: every page renders, old URLs redirect with 307,
unknown paths show "Page not found" (404), no overflow at 360x640.
critic-ui, critic-architecture and critic-security approve; each removed
assertion has an equal or stronger replacement or is obsolete by spec.
Follow-ups in T030.
