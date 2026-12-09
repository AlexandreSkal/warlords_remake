---
id: T030
title: Hub shell follow-ups from the T018 review
status: todo
implementer: codex
reviewer: claude
branch: codex/T030-hub-shell-followups
depends_on: [T018]
area: [hub]
scope: [hub/server/index.js, hub/server/update-hook.js, hub/public/routes.js, hub/public/router.js, hub/public/urls.js, hub/public/bootstrap.js, hub/public/index.html, hub/public/pages/{feedback,unit,race,models,design,levels,knowledge,production,legacy-races,legacy-race,legacy-unit,legacy-tasks}.js, hub/test/**, hub/e2e/**]
validation: [unit, e2e]
critics: [critic-ui, critic-architecture, critic-security]
max_attempts: 2
attempts: 0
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
