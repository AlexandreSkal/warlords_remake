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
attempts: 0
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

