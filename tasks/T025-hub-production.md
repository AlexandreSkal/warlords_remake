---
id: T025
title: Production section: tasks, Update status, playtests, assets
status: review
implementer: codex
reviewer: claude
branch: codex/T025-hub-production
depends_on: [T018, T011, T030]   # T030 edits index.js
area: [hub]
scope: [hub/public/pages/{tasks,playtests,assets}.js, hub/server/{assets,update-status}.js, hub/server/index.js, hub/server/update-hook.js, hub/test/**, hub/e2e/**]
validation: [unit, e2e]
critics: [critic-ui, critic-security]
max_attempts: 2
attempts: 1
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

## Implementer report

- `hub/server/index.js` registers one Production dispatch. `hub/server/update-status.js` provides Update status, asset listing and playtest routes. `hub/server/update-hook.js` records status metadata through the existing launch lifecycle.
- `hub/server/assets.js` scans recognized asset formats, associates entity descriptors and reads bounded glTF or GLB metadata without resolving model dependencies.
- `hub/public/pages/{tasks,playtests,assets}.js` renders the Update panel, playtest list and detail, and asset table. The two Update controls share status on the task board.
- `hub/test/update-hook.test.js` and `hub/e2e/{production,router,tasks}.spec.js` cover the status lifecycle, redirect, log privacy, playtests, asset ownership and phone layout. The fixtures are `hub/e2e/fixtures/content/playtests/2026-12-09-border-patrol.md` and `hub/e2e/fixtures/content/races/rangers/units/scout/preview.gltf`.

### Red

- Update status: `404 !== 200` at GET `/api/update/status` (1 failed).
- Asset library: `Expected: 200, Received: 404` at GET `/api/assets?race=rangers` (1 failed).
- Playtests: `locator.click: Test ended.` while waiting for the `Border patrol` link (1 failed).
- Task board: `Expected substring: "Last Update timed out."`, `Error: element(s) not found` (1 failed).

### Green

- Focused Update status test: `tests 1, pass 1, fail 0`. The Update hook suite passed all 10 tests.
- Focused Production e2e: `3 passed`.
- `npm test`: `tests 86, pass 83, fail 0, skipped 3`.
- `npm run test:e2e -- --workers=2`: `76 passed, 1 skipped` (Windows symlink permissions).
- `npm run validate-content`: `errors: [], warnings: [], validatedFiles: 10`.

### Blockers and open questions

- Git could not create the linked worktree index lock (`Permission denied`). Changes are in the current worktree and are uncommitted.
- The shared header handler outside the task board lives in `hub/public/components/comments.js`, outside the task scope. Applying status behavior to the header on every page requires an authorized shared component change.
- The asset scan identifies files by supported asset suffixes. Arbitrary or extensionless binaries are outside this detection. glTF validation covers model metadata and triangle accessors.
- Windows fixtures exercised the test launch paths and asset scan. Review on pc-gamer can verify the real content and launcher.

### Changes round (review items 1–7)

- `hub/public/pages/tasks.js` refreshes the header pending count after an Update request, uses the shared success wording, announces deferred comments, and pauses polling while the document is hidden. `hub/server/update-hook.js` clears the previous result when a new run starts.
- `hub/server/assets.js` caps the walk at eight directory levels and 2,000 files, caches the scan per content tree for ten seconds, caps model metadata at 1 MiB, and skips inaccessible entries. `hub/server/update-status.js` returns 400 for an invalid race filter. `hub/public/pages/assets.js` displays a warning when the scan is truncated.
- `hub/e2e/{production,router}.spec.js` covers the header counter, 200/429/409 notices, running state, hidden polling, empty states and missing playtest. `hub/test/{assets,playtests,update-hook}.test.js` covers asset ownership, scan limits, caching, model validation, permissions, symlinks, race filtering, playtest rejection and Update result reset.

#### Red

The resumed WIP already included the fixes and most regression tests. To reproduce the failures, the current tests ran against the pre-fix product files from `2903f32` in a temporary copy.

- Focused Playwright run, `4 failed`. At HTTP 200 the success notice was missing. At HTTP 429 and 409 the counter read `0 pending` instead of `1 pending`. Hidden polling made `1` status request, expected `0`.
- Focused unit run, `4 failed`. Update returned `'succeeded'` while the new run was active, expected `null`. Both scan-limit tests received `undefined` for `truncated`, expected `true`. The metadata test could not read `body.assets` from the old array response.
- Inaccessible entries, `1 failed`. The pre-fix scanner propagated `Error: Access denied` with code `EPERM` instead of returning the visible asset.

#### Green

- `npm test` — `tests 95, pass 92, fail 0, skipped 3`. The existing cooldown test returned 409 instead of 429 during a concurrent run and passed when the unit suite reran on its own.
- `npm run test:e2e -- --workers=2` — `81 passed, 1 skipped`. Used a temporary Playwright Chromium install. Windows did not grant file symlink creation, so the asset symlink test exercised a directory junction and the task symlink e2e was skipped.
- `npm run validate-content` — `errors: [], warnings: [], validatedFiles: 10`.

#### Blockers and open questions

- The branch already contains the review fixes in WIP commit `fe166f6`. Git returned `Permission denied` creating the worktree's `index.lock`. The additional asset permissions test and this report remain in the worktree.
- Verification used fixtures on Windows. Real content and launcher verification remains for review on pc-gamer.

Reviewer (Claude), attempt 1, 2026-12-09: **request changes**. pc-gamer:
npm test 86/86, e2e 77/77 x3, validate-content OK, encoding clean. Real
data: the three pages render without console errors; `/api/update/status`
shows no log contents; `/api/playtests/..%2F..%2FAGENTS` is 404.
critic-security and critic-architecture approve; critic-ui requests
changes. Fix:

1. **Blocking - header counter**: on the task board the header Update
   button no longer refreshes "N pending" (`tasks.js:79-82` stops the
   shared handler in `comments.js`). Call `refreshFeedback()` after the
   request (import it) and use the same success text as other pages.
   e2e: route `POST /api/update` to 429 with `Retry-After: 30`, click
   Update on the panel, assert the notice and the `#pending` text; also
   a 409 while running and the running state.
2. `router.spec.js:77`: assert "Playtest not found in content/playtests/."
   e2e for both empty states ("No playtest notes..." and "No assets
   found...").
3. Wording: "Last Update deferred N pending comments."; "Checking Update
   status..." uses the ellipsis character like `asyncPanel`.
4. `update-hook.js`: clear `lastResult` when a new run starts.
5. Polling skips while `document.hidden`.
6. `assets.js`: cap the walk (depth 8, 2000 files; report `truncated:
   true`), cache by content tree for 10 s, model metadata limit 1 MiB;
   `EACCES`/`EPERM` entries are skipped, not a 500. `race` that fails
   `^[a-z0-9-]+$` is 400.
7. Unit tests `hub/test/assets.test.js` and `hub/test/playtests.test.js`
   on a temp content folder: owner per layout (neutral, shared building,
   hero), invalid/truncated GLB, metadata too large, symlink skipped,
   race filter, cap; playtests: malformed front matter, bad id 404, note
   over the size limit.

Later (T034): split playtests into `hub/server/playtests.js`, reuse
`parseFrontMatter` from `files.js`, derive asset owners from the schema
layout list, and move Update status into a shared header component.
