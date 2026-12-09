---
id: T024
title: WBC2 reference panel and pairings
status: review
implementer: codex
reviewer: claude
branch: codex/T024-hub-reference-panel
depends_on: [T018, T002]
area: [hub]
scope: [hub/public/components/reference-panel.js, hub/public/pages/reference*.js, hub/server/comparisons.js, hub/server/index.js, reverse-engineering/comparisons.json, hub/test/**, hub/e2e/**]
validation: [unit, e2e]
critics: [critic-ui, critic-data]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Hub restructure step T0j from `agents/proposals/hub-structure.md`
(section 7, owner answers in 8.1). Read sections 3-6 of the proposal for
routes, page contents and data shapes.

Reference panel + `comparisons.json` + pairing UI + library on stable keys + "This record moved" + `tech-tree`/`combat` rendering + neutral Δ.

## Scope

`hub/public/components/reference-panel.js`, `hub/public/pages/reference*.js`, `hub/server/comparisons.js`, `hub/server/index.js` (routes), `reverse-engineering/comparisons.json`, `hub/test/**`, `hub/e2e/**`

## Acceptance checks (tests first)

Pairing writes never touch `content/`. An orphaned pairing shows its message. URL `/reference/units/<n>` redirects or shows "moved". A pairing survives reload.

E2E rules: locators by role and label, named landmarks; no waits on CSS
classes or timers; at 360x640 each new page has `scrollWidth <= clientWidth`.
`npm test` and `npm run test:e2e` green. Files stay UTF-8.

## From the T029 review

- e2e: a building present in the catalog without sounds shows "No sound
  found."; end that text with a period like "Could not load sounds.".
- `build_sounds.py`: archive entries with invalid names are listed under
  `unmatched.rejected` and printed as `[sounds] skipped <name>`; test it.
- `sounds.json` cache keyed by `mtimeMs` and `size`; a corrupt catalog
  gives 404 from the sound route (test it).
- Unit page: manual group section titled "Manual: <group>"; the Sounds
  group uses `aria-labelledby` instead of a duplicate `aria-label`.
- Add `reverse-engineering/scripts/build_sounds.py`,
  `reverse-engineering/scripts/test_sounds.py`, `hub/server/files.js` and
  `hub/public/**` to this task's scope for these changes.

## Implementer report

### Changed files

- `hub/server/comparisons.js`, `hub/server/index.js` and
  `reverse-engineering/comparisons.json` add the pairing API and its
  separate store. The API checks that the entity exists and accepts unique
  stable keys from its matching dataset. Writes are serialized and atomic.
- `hub/public/components/reference-panel.js` and the race, unit, building,
  race hero, heroes, school and spell pages add persistent pairings, orphan
  removal and field-by-field comparisons. Δ is Warlords minus WBC2. Building
  comparisons follow the selected Warlords level.
- `hub/public/components/reference-page.js`,
  `hub/public/pages/reference-nested.js`, `hub/public/reference-data.js`,
  `hub/public/reference.js` and `hub/server/files.js` add stable library
  links, the moved page, construction tiers and structured combat data.
  Legacy manual rows retain their original addresses.
- `hub/public/components/panel.js`, the reference page and server loader,
  `hub/test/sounds-route.test.js` and
  `reverse-engineering/scripts/{build_sounds,test_sounds}.py` cover the T029
  findings for accessible names, empty states, corrupted catalogs and
  rejected archive entries.
- `hub/e2e/{reference-pairings,reference-library,reference-duplicates,reference,heroes-magic,sounds}.spec.js`
  and the small fixtures in `hub/e2e/fixtures/{reference,reverse-engineering}/`
  exercise the HTTP API, library, pairings and rendering at 360 × 640.

### Failing runs before implementation

```text
pairing API persists a stable key outside content
Expected: 200
Received: 404

a unit comparison survives reload with a neutral numeric delta
locator.selectOption: Test timeout of 30000ms exceeded.
waiting for getByRole('region', { name: 'WBC2 reference' }).getByRole('combobox', { name: 'Reference record' })

the library links directly to stable records and handles old URLs
Expected: "/reference/units/URES"
Received: "/reference/units/0"

a legacy URL without a stable mapping offers a library search
Locator: getByRole('heading', { name: 'This record moved' })
Error: element(s) not found

the WBC2 library renders tech-tree tiers and nested combat rules
waiting for getByRole('link', { name: 'Tech tree', exact: true })

comparison rows missing: "Armor fire 2 3 −1" and "Cost gold 45 30 +15"

AssertionError [ERR_ASSERTION]: reload a changed size with the same timestamp
200 !== 404

a building in the catalog without sounds shows the empty state
Locator: getByRole('region', { name: 'Sounds' }).getByText('No sound found.', { exact: true })
Error: element(s) not found

KeyError: 'rejected'
FAILED (failures=1, errors=1)
```

### Passing runs

```text
npm test
tests 79 | pass 76 | fail 0 | skipped 3

npm run test:e2e -- --workers=4
1 skipped
70 passed (41.5s)

npm run validate-content
{"errors":[],"warnings":[],"validatedFiles":10}

python -B -m unittest (reverse-engineering/scripts)
Ran 23 tests in 8.829s
OK (skipped=8)
```

### Blockers and open questions

- Git staging failed in the sandbox with
  `fatal: Unable to create '…/worktrees/warlords-T024/index.lock': Permission denied`.
  The implementation and report remain in the current worktree.
- Validation used Windows fixtures. The Python suite skipped eight checks
  requiring local inputs. The Hub skipped its Windows symlink checks.
  Validation against regenerated WBC2 data is pending on pc-gamer.

### Last changes round

- `hub/public/components/reference-panel.js` omits absent notices, groups
  records by race or faction, sorts names within each group, filters by
  name, key or group, and restores focus after pairing changes. The
  comparison region supplies the accessible name.
- `hub/public/api.js` preserves JSON errors and falls back to the HTTP
  status text for other error responses.
- `hub/server/comparisons.js` sorts paths and pairing arrays before
  writing, and treats an unavailable dataset as empty for validation.
- `hub/e2e/reference-pairings.spec.js` covers request rejections, ordering
  on disk, stable picker options, filtering, save errors, focus, and the
  empty, paired and orphaned panel states using the committed fixtures.
- `hub/README.md` documents the pairing store, API and dataset keys.
  Removed `hub/public/components/unit-reference.js` and
  `hub/public/components/legacy-design.js`, which had no remaining callers.

#### Failing runs before the fixes

```text
Unit without a pairing and orphaned pairing
Expected substring: not "null"
Received string: "WBC2 referenceWBC2 balance is not a targetnullnullBrowse ..."
2 failed

Pairing API persists a stable key outside content
Expected: ["units:ACMS", "units:ASBL", "units:URES"]
Received: ["units:URES", "units:ACMS", "units:ASBL"]
1 failed, 4 passed, 1 skipped

Save and orphan removal focus
Expected: focused
Received: inactive

Picker group Rangers
Expected: ["Moss Sentinel (URES)"]
Received: []

Non-JSON save failure
Expected: "Could not save pairing. Internal Server Error"
Received: "Could not save pairing. Unexpected token 'S', \"Server error\" is not valid JSON"
4 failed, 3 passed, 1 skipped
```

#### Passing runs

```text
npm test
tests 85 | pass 82 | fail 0 | skipped 3

npm run test:e2e -- --workers=4
2 skipped
84 passed (41.6s)

npm run validate-content
{"errors":[],"warnings":[],"validatedFiles":10}
```

#### Blockers and open questions

- Git staging failed with `index.lock: Permission denied` in the sandbox.
  The fixes and report are in the worktree without commits.
- The Windows runs used committed fixtures and skipped five symlink checks
  across the two suites, including the new pairing rejection case. The
  reviewer can exercise those checks and regenerated WBC2 data on pc-gamer.

Reviewer (Claude), attempt 1, 2026-12-09: **request changes** (last
round). Rebased on main (T021, T022 merged; `index.js` and the reference
combat fixture merged by the reviewer). pc-gamer: npm test 85/85, e2e
82/82 x3, Python OK. Real data: pairing Knight with AHDX writes only
`reverse-engineering/comparisons.json`, survives reload; `/reference/units/0`
redirects to `/AAAR`. critic-data and critic-security approve; critic-ui
requests changes. Fix:

1. **Blocking - "nullnull"** (`reference-panel.js:75-79`): the panel shows
   the literal text "nullnull" (native `append` with null children). Build
   it with `el()` or filter nulls; e2e asserts the panel does not contain
   "null" (with and without a pairing, and in the orphan test).
2. POST rejection tests: content paths `../AGENTS.md`, `/etc/passwd`, a
   missing file, backslashes, a symlink in `content/` (skip on Windows);
   415 for `text/plain` and form posts; 413 over 32 KB; 404 for PUT and
   DELETE. `loadReference(...)?.rows ?? []` so a missing dataset is 400.
3. `comparisons.json` written with sorted keys and sorted arrays.
4. Picker: options sorted by name, grouped by race or faction with
   `<optgroup>`, plus a labelled filter field ("Filter reference
   records"); e2e: every option value starts with `<dataset>:` and none is
   digits only.
5. Save error path: `api.js` reads JSON inside a try and falls back to the
   status text; e2e with a stubbed 500 shows "Could not save pairing.".
   After save, focus the new pairing link; after remove, the picker.
6. Delete the dead `components/unit-reference.js` and
   `components/legacy-design.js`. `hub/README.md` documents
   `comparisons.json` and `GET/POST /api/comparisons` with the key rule
   per dataset. The table has no `aria-label` duplicating its region.

Later (T033): orphaned pairings report and cleanup, Host header check.
