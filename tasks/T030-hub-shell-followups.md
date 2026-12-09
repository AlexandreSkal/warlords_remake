---
id: T030
title: Hub shell follow-ups from the T018 review
status: done
implementer: codex
reviewer: claude
branch: codex/T030-hub-shell-followups
depends_on: [T018]
area: [hub]
scope: [hub/server/index.js, hub/server/update-hook.js, hub/public/routes.js, hub/public/router.js, hub/public/urls.js, hub/public/bootstrap.js, hub/public/index.html, hub/public/pages/{feedback,unit,race,models,design,levels,knowledge,production,legacy-races,legacy-race,legacy-unit,legacy-tasks}.js, hub/test/**, hub/e2e/**]
validation: [unit, e2e]
critics: [critic-ui, critic-architecture, critic-security]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Close the should-fix findings from the T018 review.

## Requirements

1. One batch rule: export `selectUpdateBatch(comments, racePaths)` from
   `update-hook.js`; the inbox "Next Update" marker uses it (no copy in
   `index.js`).
2. `urls.js` is the single source of entity URLs: add `buildingUrl`; the
   server and `unit.js` import it instead of building URLs by hand.
3. Redirect routes are marked in `routes.js` (for example `redirect`);
   the server builds its redirect map from them. Page-module tests skip
   redirect ids; delete the dead legacy page modules.
   `router.test.js` loops over the exported `routes`.
4. Client reference links use stable keys (`/reference/units/URES`).
5. Feedback inbox: the filter has a visible label; only a `role="status"`
   count is live, not the table.
6. e2e: negative redirect tests (`//evil.example/design`,
   `/design/races/%2e%2e/x`, `/models/a%2Fb` give no 307, or a
   `Location` starting with a single `/`); keyboard orbit on the model
   panel (ArrowLeft changes something observable; presets set
   `aria-pressed`).
7. Nits: nav sections without duplicate region landmarks; race page hero
   class and school links in a list; unit stat Comment button inside the
   `dd`; "Back to <race name>".
8. Server caches: GLB dashboard data by `mtime`; `/api/changes` cached by
   path + HEAD (or at most 2 git processes); inbox memoizes reference
   loads per request.

## Validation

`cd hub && npm test && npm run test:e2e`. Files stay UTF-8.

## Implementer report

### Changed files

- `hub/server/update-hook.js` and `hub/server/index.js` share the Update
  batch rule. The server memoizes reference loads per inbox request, caches
  GLB metadata by mtime and caches change history by path and HEAD.
  Inbox reference links use the server's dataset mapping and prefer unique
  stable keys. The existing routes handle these changes.
- `hub/public/routes.js` declares legacy redirects, and the server builds
  its lookup from those declarations. Removed the unused page modules
  `design.js`, `knowledge.js`, `levels.js`, `models.js`, `production.js`,
  and `legacy-{race,races,tasks,unit}.js` under `hub/public/pages/`.
- `hub/public/urls.js` supplies entity URL helpers. `hub/public/index.html`
  and the `feedback.js`, `race.js`, and `unit.js` pages apply the shell,
  inbox, and entity accessibility changes.
- `hub/test/{hub-shell-followups,router}.test.js` and
  `hub/e2e/{hub-shell-followups,router}.spec.js` cover batch selection,
  page modules, malformed redirects, inbox links and filtering, and
  keyboard orbit using the committed fixtures.

### Failing runs

The batch-selection test was replayed against a temporary archive of the
pre-WIP Hub. The inbox link test ran against the resumed WIP before its
fix. The first full browser run also found the obsolete renderer check.

```text
✖ Update selects the oldest twenty eligible comments and counts the rest
  TypeError: update.selectUpdateBatch is not a function
  tests 1, pass 0, fail 1

✖ the inbox links old unit and manual comment targets to the right records
  Expected: "/reference/manual/0"
  Received: "/reference/units/0"
  1 failed

✖ every route module exports a renderer in the browser
  Expected: []
  Received: ["design", "legacy-races", "legacy-race", "legacy-unit",
    "levels", "models", "knowledge", "legacy-tasks", "production"]
  1 failed, 1 skipped, 42 passed
```

### Passing runs

```text
npm test
tests 69, pass 67, fail 0, skipped 2

npm run test:e2e -- --config=node_modules/t030-playwright.mjs --workers=3
44 passed, 1 skipped

npm run validate-content
{"errors":[],"warnings":[],"validatedFiles":10}
```

The ignored local Playwright config selected the downloaded Chromium
executable in headless mode after the standard installation failed to
resolve the FFmpeg download hosts. The full e2e suite ran with no test
filter. The skips were existing Windows symlink tests.

### Blockers and open questions

- Requirements 4 and 6 are partial. The inbox uses stable unit keys and
  the keyboard orbit test passes. The reference table, matched-manual link,
  and comparison picker still emit positional URLs. The camera preset
  buttons still lack `aria-pressed`. Targeted probes returned
  `/reference/units/0` instead of `/reference/units/URES` and a missing
  `aria-pressed` attribute instead of `true`. Completing these pieces
  requires scope approval for `hub/public/components/reference-page.js`,
  `hub/public/components/unit-reference.js`, and
  `hub/public/components/model-panel.js`.
- Git staging failed because the sandbox denied creation of the worktree's
  `index.lock`. The resumed changes and this report remain in the worktree.

Reviewer (Claude), 2026-12-09: **approve**. pc-gamer: npm test 69/69,
e2e 45/45 x2, validate-content clean, no assertion removed. critic-ui,
critic-architecture and critic-security approve. Deferred items (stable
keys in reference library links, `aria-pressed` on camera presets) and
the critics' should-fix items moved to T031.
