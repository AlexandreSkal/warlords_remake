---
id: T027
title: Hub search
status: review
implementer: codex
reviewer: claude
branch: codex/T027-hub-search
depends_on: [T018, T024]
area: [hub]
scope: [hub/public/components/search.js, hub/server/search-index.js, hub/server/index.js, hub/test/**, hub/e2e/**]
validation: [unit, e2e]
critics: [critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Hub restructure step T0m from `agents/proposals/hub-structure.md`
(section 7, owner answers in 8.1). Read sections 3-6 of the proposal for
routes, page contents and data shapes.

Search (F1): a client index of entities, reference rows, guide pages and tasks; results grouped by type; ARIA combobox; `/` shortcut; "No results". Until this task merges, the header has no search field.

## Scope

`hub/public/components/search.js`, `hub/server/search-index.js`, `hub/server/index.js` (route), `hub/test/**`, `hub/e2e/**`

## Acceptance checks (tests first)

Index from fixtures. Keyboard-only flow: `/` → type → arrows → Enter opens the page. No results message.

E2E rules: locators by role and label, named landmarks; no waits on CSS
classes or timers; at 360x640 each new page has `scrollWidth <= clientWidth`.
`npm test` and `npm run test:e2e` green. Files stay UTF-8.

## Implementer report

- `hub/server/search-index.js` builds the index from design entities, WBC2
  records, guide pages and tasks. It omits ambiguous reference keys and
  supports a missing reference directory.
- `hub/server/index.js` serves `GET /api/search-index` and loads the search
  component in the shared Hub shell, including server-rendered task pages.
- `hub/public/components/search.js` adds the header combobox, grouped
  results, the `/` shortcut, arrow and Enter navigation, and “No results”.
- `hub/e2e/search.spec.js` checks canonical URLs and the keyboard flow at
  360 × 640, including the empty state and horizontal overflow.
  `hub/test/search-index.test.js` verifies entity indexing without extracted
  data. Both use the existing committed fixtures in `hub/e2e/fixtures/`.

### Failing runs

```text
npm run test:e2e -- e2e/search.spec.js
  the search index links fixture records to their canonical pages
    Expected: 200
    Received: 404
  1 failed

npm run test:e2e -- e2e/search.spec.js -g keyboard
  search works by keyboard and fits the phone viewport
    Locator: getByRole('search', { name: 'Hub search' }).getByRole('combobox', { name: 'Search the Hub' })
    Expected: focused
    Error: element(s) not found
  1 failed

node --test test/search-index.test.js
  search includes game entities when reference data is absent
    AssertionError [ERR_ASSERTION]: /races/rangers/hero
    + undefined
    - 'Ranger Champion'
  ℹ fail 1
```

The first full browser run also caught an empty search status competing with
the warning on the malformed reference page. The search status now stays
hidden while the field is inactive. The existing warning test passed on rerun.

### Passing runs

```text
npm test
  ℹ tests 86
  ℹ pass 83
  ℹ fail 0
  ℹ skipped 3

npm run test:e2e
  2 skipped
  86 passed (40.5s)

npm run validate-content
  {"errors":[],"warnings":[],"validatedFiles":10}
```

All three commands exited successfully on Windows. The skips are existing
Windows-specific cases. The browser run used a local Playwright Chromium cache
under `hub/node_modules/`. Review on `pc-gamer` can exercise the index against
the generated WBC2 data.

The sandbox denied Git access to create the worktree's `index.lock`. The
implementation and report remain in the current worktree.

### Final review round

- `hub/server/search-index.js` uses qualified reference titles, skips malformed
  records in the search reader, and encodes region query values.
- `hub/public/components/search.js` ranks exact and prefix matches first within
  each group, caps each group at eight options with the remaining count, and
  places Reference last. Search status messages overlay the header and the
  active option has an inset outline.
- `hub/test/search-index.test.js`, `hub/test/fixtures/search-content/` and
  `hub/test/fixtures/search-reference/` cover malformed race and unit JSON,
  region URLs, and same-name buildings at two levels. `hub/e2e/search.spec.js`
  covers grouped ranking and limits, phone layout, loading and HTTP 500, the
  active outline, Escape, and slash inside the reference filter.

Failing runs before the fixes (excerpts):

```text
node --test test/search-index.test.js
  search distinguishes reference buildings by level
  + title: 'Crystal Mine'
  - title: 'Crystal Mine (level 1)'
  + title: 'Crystal Mine'
  - title: 'Crystal Mine (level 2)'

npm run test:e2e -- e2e/search.spec.js -g ranks
  Expected: "Units"
  Received: "Reference"
  1 failed

node --test --test-name-pattern malformed test/search-index.test.js
  SyntaxError: Expected property name or '}' in JSON at position 2 (line 2 column 1)
  ℹ fail 1

node --test --test-name-pattern encodes test/search-index.test.js
  + '/world/world?region=river&hill#east'
  - '/world/frontier?region=river%26hill%23east'
  ℹ fail 1

npm run test:e2e -- e2e/search.spec.js
  search works by keyboard and fits the phone viewport
    Expected: 169.125
    Received: 190.125
  search announces loading and an index error without opening results
    Expected: "Loading..."
    Received: ""
  2 failed, 3 passed
```

Passing full suites on Windows:

```text
npm test
  ℹ tests 103
  ℹ pass 100
  ℹ fail 0
  ℹ cancelled 0
  ℹ skipped 3

npm run test:e2e
  2 skipped
  104 passed (58.0s)

npm run validate-content
  {"errors":[],"warnings":[],"validatedFiles":10}
```

The first full unit run timed out in `a new Update clears the previous result
while running` during the parallel browser run. The full unit suite passed
when rerun on its own. The sandbox denied creation of the worktree's
`index.lock` during staging, so the fixes, fixtures, and report remain in the
worktree.

Reviewer (Claude), attempt 1, 2026-12-14: **request changes** (last
round). pc-gamer: npm test 86/86, e2e 88/88 x2; real data: `/`, "knight"
and Enter open the Knight page. critic-security approves; critic-ui
requests changes. Fix:

1. **Blocking**: `search-index.js:61` drops the qualifier when a row has
   `name`, so records with the same name look identical. Always use
   `rowName(row, index, dataset)`. Test two buildings with the same name
   and different levels.
2. At most 8 results per group with "N more" text; exact and prefix
   matches first; own content, Guide and Tasks before Reference.
3. One invalid `unit.json` or `race.json` is skipped, not a 500.
4. `encodeURIComponent` on `region.id`.
5. "No results" does not push the page down; a "Loading..." state while
   the index loads; the active option has a visible outline.
6. e2e: index 500 shows an error, Escape closes, `/` typed in another
   field does not open search.
