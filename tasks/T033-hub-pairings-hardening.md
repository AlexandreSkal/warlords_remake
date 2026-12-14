---
id: T033
title: Pairings cleanup and Host header check
status: changes
implementer: codex
reviewer: claude
branch: codex/T033-hub-pairings-hardening
depends_on: [T024]
area: [hub]
scope: [hub/public/pages/reference.js, hub/server/comparisons.js, hub/server/index.js, hub/server/host-check.js, hub/public/pages/reference-*.js, hub/README.md, hub/test/**, hub/e2e/**]
validation: [unit, e2e]
critics: [critic-security, critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: false
---

## Goal

Follow-ups from the T024 review.

1. **Orphaned pairings report.** A pairing whose content file or reference
   key no longer exists is listed on a Reference page section "Orphaned
   pairings" with a Remove button per row (same POST API). Empty state
   "No orphaned pairings.".
2. **Host header allowlist** (DNS rebinding). Requests whose `Host` is not
   `localhost`, `127.0.0.1`, the machine host name, a LAN IPv4 address of
   the machine, or a name in `HUB_ALLOWED_HOSTS` (comma list) get 421.
   Applies to every route; documented in `hub/README.md`.

## Acceptance

- Unit: host check accepts the allowed forms (with and without port) and
  rejects `evil.example`, an empty Host and a mismatched IP.
- e2e: an orphan fixture pairing shows in the report and Remove clears it.
- Follow the `tdd` skill. No secrets in files.

## Implementer report

- `hub/server/host-check.js` and `hub/server/index.js` enforce the Host
  allowlist before routing. `hub/README.md` documents the configuration.
- `hub/server/comparisons.js` reports missing content paths and reference
  keys through `GET /api/comparisons?orphaned` and removes stored orphans
  through the existing POST. The query uses the existing API dispatch.
- `hub/public/pages/reference-record.js` shows the report on Reference
  record pages. That renderer is in scope. The library index uses a
  different renderer outside the task scope.
- `hub/test/host-check.test.js` checks allowed hosts with and without
  ports and rejects invalid hosts before dispatch. The new
  `hub/e2e/reference-orphaned-pairings.spec.js` uses
  `hub/e2e/fixtures/reference-orphaned-pairings.json` and the worker option
  in `hub/e2e/hub-fixture.js` to verify both removals, persistence after
  reload, and preservation of a valid pairing.

Failing runs before the fixes:

```text
node --test test/host-check.test.js
✖ the Hub requires an allowed Host before dispatching requests
AssertionError [ERR_ASSERTION]: "evil.example" at /
200 !== 421

npm.cmd run test:e2e -- reference-orphaned-pairings.spec.js
Locator: getByRole('region', { name: 'Orphaned pairings' })
Expected: visible
Timeout: 5000ms
Error: element(s) not found
1 failed
```

Passing runs on Windows using Node 24 and Chromium:

```text
node --test test/host-check.test.js
1 passed, 0 failed

npm.cmd run test:e2e -- reference-orphaned-pairings.spec.js
1 passed (7.1s)

npm.cmd test
97 passed, 3 skipped, 0 failed

npm.cmd run test:e2e
100 passed, 2 skipped

npm.cmd run validate-content
{"errors":[],"warnings":[],"validatedFiles":10}
```

Git could not create the linked worktree's `index.lock` (permission
denied). The changes are left in the worktree as requested. No push was
attempted.

Reviewer (Claude), attempt 1, 2026-12-14: **request changes** (last
round). pc-gamer: npm test 100/100, e2e 102/102 x2; real data: LAN IP,
localhost and host name give 200, `evil.example` 421. critic-security
approves; critic-ui requests changes. `pages/reference.js` added to the
scope. Fix:

1. **Blocking - data loss**: `comparisons.js:56-63` lists valid pairings
   as orphaned when a dataset file is missing (`missing: true`, as on a
   fresh clone). Never mark them orphaned; show "Could not check
   <dataset>: reference data is missing." Unit and e2e test.
2. **Blocking**: show the report once, on `/reference`, not on every
   record page.
3. Removing a pair that another tab already removed succeeds; use
   `Object.hasOwn` for paths.
4. After Remove, focus stays next to the removed row and the removal is
   announced. e2e: load error with Retry, failed Remove.
5. Host check also accepts `<host name>.local`. README: entries in
   `HUB_ALLOWED_HOSTS` are names without a port.
