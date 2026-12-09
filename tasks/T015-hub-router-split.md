---
id: T015
title: Split app.js into router, page modules and shared components
status: done
implementer: codex
reviewer: claude
branch: codex/T015-hub-router-split
depends_on: [T005, T008, T014, T028, T029]   # same app.js
area: [hub]
scope: [hub/server/index.js, hub/public/**, hub/test/**, hub/e2e/**]
validation: [unit, e2e]
critics: [critic-ui]
max_attempts: 2
attempts: 2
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

`hub/public/**`, `hub/test/**`, `hub/e2e/**`, and `hub/server/index.js`
for module delivery and shared shell routing as described in the review.

## Acceptance checks (tests first)

Router: every old and new route → a page id. Current e2e green. A failing panel API leaves the rest of the page rendered.

E2E rules: locators by role and label, named landmarks; no waits on CSS
classes or timers; at 360x640 each new page has `scrollWidth <= clientWidth`.
`npm test` and `npm run test:e2e` green. Files stay UTF-8.

## Implementer report

### Review follow-up

- `hub/server/index.js` builds the public JavaScript allowlist at startup
  from regular files and directories. It serves modules as UTF-8 JavaScript
  and uses the client route matcher for shell delivery. Task and knowledge
  pages retain their existing data-dependent HTTP status codes.
- `hub/public/index.html` loads `bootstrap.js`. The legacy
  `hub/public/app.js` was removed. The standard server runs the modules
  directly, with no delivery shim.
- `hub/test/router.test.js` checks real HTTP responses for modules,
  traversal and encoded-dot rejection, direct routes, and unknown paths.
  `hub/test/files.test.js` and `hub/test/update-hook.test.js` copy the
  public files into their isolated Hub instances. Existing assertions
  were preserved.

Red, before changing the server or shell:

```text
node --test test/router.test.js
AssertionError [ERR_ASSERTION]: /bootstrap.js
404 !== 200
AssertionError [ERR_ASSERTION]: /pages/../reference.js
200 !== 404
AssertionError [ERR_ASSERTION]: /races/rangers/buildings/hall
404 !== 200
tests 5
pass 2
fail 3
```

Green, on Windows with the committed fixtures:

```text
npm test
tests 61
pass 59
fail 0
skipped 2

npm run test:e2e
1 skipped
28 passed (25.8s)
```

The E2E run covered direct navigation, the 360 × 640 viewport, focus,
and sound-panel retry. The skips require Windows file symlink permission.
There are no open implementation questions. Git staging failed with
`index.lock: Permission denied`, so the follow-up and this report are
left in the current task worktree.

### Initial implementation

The sound panel retry and keyboard skip/focus work through the existing
entry point. The modular entry point and route stubs are prepared and were
exercised with a temporary local asset and page delivery shim. The
standard server still needs to be wired to the modular entry point.

### Changed files

- `hub/public/app.js`, `index.html`, and `style.css` add panel retry,
  landmark focus, and the skip link to the current Hub.
- `hub/public/bootstrap.js`, `router.js`, `api.js`, `dom.js`,
  `reference-data.js`, `components/*.js`, and `pages/*.js` contain the
  prepared split, breadcrumbs, comment counts, and new empty pages.
- `hub/test/router.test.js` checks page IDs and route parameters.
  `hub/e2e/router.spec.js` covers retry, direct navigation, focus, and every
  new page at 360 × 640 using the existing committed Hub fixtures.

### Red

Before adding panel retry, the reference record and sound error both
rendered but the retry control was absent.

```text
npm run test:e2e -- router.spec.js --workers=1
Error: locator.click: Test timeout of 30000ms exceeded.
waiting for getByRole('main').getByRole('region', { name: 'Sounds' }).getByRole('button', { name: 'Retry' })
1 failed
```

The new direct navigation check failed before modular delivery.

```text
GET /races/rangers/buildings/hall
Expected: 200
Received: 404
```

### Validation

```text
npm test
tests 58
pass 56
fail 0
skipped 2

npm run test:e2e -- router.spec.js sounds.spec.js sounds-missing.spec.js --workers=2
7 passed

npm run test:e2e -- --workers=4
2 failed
1 skipped
26 passed
```

The two standard E2E failures are the new direct-route and mobile
checks. The existing tests passed with their assertions intact, apart
from the existing symlink skip on Windows. With the temporary local
delivery shim, the full E2E run reported `28 passed, 1 skipped`.
The route, viewport, focus, and panel tests all passed.

### Initial blockers

- `hub/server/index.js` uses an explicit JavaScript asset allowlist and
  an HTML route allowlist. It needs scope approval to serve the page
  modules and send the Hub shell for the new URLs. The standard
  `/app.js` still uses the legacy entry point, and the temporary
  validation shim is excluded from the worktree.
- Git denied creation of the current worktree's `index.lock` during
  staging. Changes are in the worktree on `codex/T015-hub-router-split`,
  pending commits.

## Review

Reviewer (Claude), attempt 1, 2026-12-09: **scope extended**, continue.
`hub/server/index.js` is now in scope for these two changes only:

1. Serve the client modules: any `.js` file under `hub/public/`
   (`pages/`, `components/`, and the root modules) as
   `text/javascript; charset=utf-8`. Build the allowlist at startup from
   a directory walk (no symlinks, names `[a-z0-9-]+\.js`), or check the
   resolved path stays under `hub/public/`. `../`, encoded dots and
   unknown names give 404; test it in `hub/test/`.
2. Send the Hub shell (`index.html`) for every route the client router
   knows. Share one route list between `router.js` and the server (for
   example the server imports the route patterns from
   `hub/public/router.js`, or both import a small `routes.js`), so they
   cannot drift. Unknown paths keep returning 404.

Then switch `index.html` to the new entry point, so the modules are what
actually runs (no legacy `/app.js` path left, unless a test still needs
it; say so in the Report). Remove the temporary shim. All existing e2e
green without weakened assertions, plus the new route, viewport, focus
and panel tests.

Reviewer (Claude), attempt 2, 2026-12-09: **approve**. pc-gamer: npm test
61/61, e2e 29/29 x3; no test line removed; non-ASCII preserved. Real
data: all old pages render with no console errors, reference records
and sounds work; `/app.js`, traversal and unknown paths give 404.
critic-ui, critic-architecture and critic-security approve. Follow-ups
moved to T018.
