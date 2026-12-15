---
id: T033
title: Pairings cleanup and Host header check
status: done
implementer: codex
reviewer: codex
branch: codex/T033-hub-pairings-hardening
depends_on: [T040, T041, T042, T043, T044, T045]   # deferred behind the redesign (owner, 2026-12-14)
area: [hub]
scope: [hub/public/pages/reference.js, hub/server/comparisons.js, hub/server/index.js, hub/server/host-check.js, hub/public/pages/reference-*.js, hub/README.md, hub/test/**, hub/e2e/**]
validation: [unit, e2e]
critics: [critic-security, critic-ui]
max_attempts: 2
attempts: 2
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

### Final review round

- `hub/server/comparisons.js` reports missing datasets separately from
  orphaned pairs, uses own-property checks, and makes removal idempotent.
- `hub/public/pages/reference.js` shows the report on `/reference` with
  missing-data warnings, adjacent focus, and a live removal announcement.
  `hub/public/pages/reference-record.js` renders the record only.
- `hub/server/host-check.js` accepts the machine's `.local` name.
  `hub/README.md` documents port-free allowlist entries and the updated
  pairings API.
- `hub/test/comparisons.test.js` and `hub/test/host-check.test.js` cover
  missing datasets, repeat removal, own properties, and `.local`.
  `hub/e2e/reference-orphaned-pairings.spec.js` and
  `hub/e2e/reference-unavailable-pairings.spec.js` use the small JSON
  fixtures of the same names under `hub/e2e/fixtures/`. They cover the
  report location, missing data, Retry, failed Remove, and keyboard focus.

Failing runs before the fixes (excerpts):

```text
node --test hub/test/comparisons.test.js
✖ the orphan report skips unavailable datasets and still detects missing content
+ pair: 'units:REMOVED'
+ path: 'races/rangers/units/sentinel/unit.json'

npm.cmd run test:e2e -- reference-unavailable-pairings.spec.js
Locator: getByRole('region', { name: 'Orphaned pairings' }).getByText('Could not check units: reference data is missing.')
Expected: visible
Error: element(s) not found

npm.cmd run test:e2e -- reference-orphaned-pairings.spec.js -g "appears once"
Locator: getByRole('region', { name: 'Orphaned pairings' })
Expected: 1
Received: 0

node --test hub/test/comparisons.test.js
✖ repeating removal of a missing content pairing succeeds
+ status: 400
- status: 200

npm.cmd run test:e2e -- reference-orphaned-pairings.spec.js
Expected: focused
Received: inactive

node --test hub/test/host-check.test.js
✖ the Hub requires an allowed Host before dispatching requests
421 !== 200
```

Passing runs on Windows:

```text
npm.cmd test
ℹ pass 103
ℹ fail 0
ℹ skipped 3

npm.cmd run test:e2e -- --reporter=dot
2 skipped
107 passed (1.0m)

npm.cmd run validate-content
{"errors":[],"warnings":[],"validatedFiles":10}
```

Git staging failed because the sandbox denied creation of the linked
worktree's `index.lock`. The changes are left in the worktree.

## Review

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

### Resumption review (Codex)

The existing report treated a missing content root as missing entities.
The regression test first returned a report where it should reject the
request. The handler now returns 503 instead of classifying pairings when
the content root is unavailable. Targeted comparisons tests passed.

### Final review (Codex)

Approved with no further blocking findings. On pc-gamer, 118 unit tests,
119 browser tests in each of two runs, and content validation passed.
