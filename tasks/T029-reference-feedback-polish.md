---
id: T029
title: Reference feedback, sounds and tests polish (T014 and T028 reviews)
status: done
implementer: codex
reviewer: claude
branch: codex/T029-reference-feedback-polish
depends_on: [T028]   # same hub/public/app.js
area: [hub, data]
scope: [hub/public/**, hub/server/index.js, hub/server/files.js, hub/test/**, hub/e2e/**, reverse-engineering/scripts/parse_units.py, reverse-engineering/scripts/test_units.py, reverse-engineering/scripts/build_sounds.py, reverse-engineering/scripts/test_sounds.py, reverse-engineering/scripts/fixtures/sounds/**]
validation: [unit, e2e]
critics: [critic-ui, critic-data, critic-security]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Close the should-fix findings from the T014 and T028 reviews.

## Requirements

1. `hub/public/app.js:355`: on the unit page, the per-group manual section
   sends feedback to `manual_by_race.<group>`, the same target as the
   matched manual page. Comments on one manual entry live under one target.
2. Matched manual page: one comment button on the heading (not one per
   field, all on the same target). Its history also lists comments made
   earlier on the legacy target `units.json#<manual_index>`.
3. The duplicate `manual_index` warning does not hide "All manual rows
   matched."; the empty state hides only for read failures.
4. e2e for the "Raw data by file" panel: collapsed by default, has a
   Comment button, and no "Raw data by file" column in tables.
5. Server: a `manual_by_race.<group>` feedback target is accepted only if
   `units.json[manual_index]` has the same name and group.
6. `parse_units.py`: a titan row without hits is reported as `no hits`,
   not `ambiguous`. Add a real-data test (`skipUnless` the extracted data
   exists, like `test_xcr.py`) that checks `140/144 manual rows matched`
   on a temporary copy.
7. Nits: optgroup "Manual" renamed "Matched manual rows" (drop the
   trailing " · Manual" from those options); picker e2e uses
   `getByRole('group', { name })` and checks a known unit name.

### Sounds (T028 review)

8. Sounds block grouped by kind (Select, Order, Ready, Deathblow, Other),
   buttons in a wrapping row without bullets; `audio { max-width: 100% }`.
   Buttons have `aria-label` "Play <label>".
9. The Sounds block has a Comment button (target field `sounds`).
10. Without `sounds.json`, `/api/reference/sounds` returns `missing: true`
    and the block shows "Sound catalog not built (run build_sounds.py)"
    as `role="status"`, not "No sound found". A failing sounds API shows
    "Could not load sounds." in the block; the rest of the page renders.
11. A file listed in `sounds.json` but missing on disk gives 404 from the
    route. Build a `Set` of listed names, cached by `mtime`.
12. Tests: building without sounds; play error (route 404 -> notice
    "Unable to play"); one shared `<audio>` reused by two clicks;
    `waitForResponse` for the building WAV; hostile archive entry names
    (`../evil.wav`, `sub/x.wav`, `a.wav`) are skipped by
    `build_sounds.py`; a symlinked listed WAV pointing outside gives 404
    (skip on Windows).

## Validation

`cd hub && npm test && npm run test:e2e`; Python tests. Files stay UTF-8.

## Implementer report

Changed files

- `hub/public/app.js` and `hub/public/style.css` share manual feedback
  targets, show legacy comments in matched-row history, distinguish warnings
  from read failures, and render the comparison picker and grouped sounds.
- `hub/server/files.js` and `hub/server/index.js` validate manual links
  against the original rows, expose catalog availability, and cache the WAV
  allowlists by modification time.
- `hub/test/sounds-route.test.js` and the Playwright specs
  `reference.spec.js`, `reference-duplicates.spec.js`, `sounds.spec.js`,
  and `sounds-missing.spec.js` cover the API and browser behavior. The small
  fixtures are under `hub/e2e/fixtures/reference/`, `reference-duplicates/`,
  and `reference-no-sounds/`.
- `reverse-engineering/scripts/parse_units.py` reports titan rows without
  Hits. `test_units.py` covers that diagnostic and checks the real match
  count on a temporary copy when data is present. `test_sounds.py` covers
  archive path separators. The existing name filter already passed that
  test.

Failing runs before the fixes (output excerpts)

```text
npm run test:e2e -- reference.spec.js -g "a matched manual row"
Locator: getByText('Earlier manual feedback.')
Expected: visible
Error: element(s) not found
1 failed

npm run test:e2e -- reference.spec.js
feedback rejects manual links with the wrong name, group or index
Expected: 400
Received: 201
Locator: getByText('All manual rows matched.')
Expected: visible
Error: element(s) not found

node --test test/sounds-route.test.js
actual: { unit: null, building: null }
expected: { unit: null, building: null, missing: true }

npm run test:e2e -- sounds.spec.js -g "without a catalog"
Expected: "Sound catalog not built (run build_sounds.py)"
Error: element(s) not found
1 failed

python -m unittest discover -s reverse-engineering/scripts -p test_units.py
FAIL: test_titan_without_hits_gets_its_own_diagnostic
AssertionError: 'no hits Humans / Golden Guardian' not found in "[units] ambiguous Humans / : units=['ATHX'] rows=[0]\n..."
FAILED (failures=1, skipped=1)
```

Passing runs (output excerpts)

```text
npm test
tests 39
pass 37
fail 0
skipped 2

npm run test:e2e
1 skipped
24 passed (19.9s)

python -m unittest discover -s reverse-engineering/scripts -v
Ran 23 tests
OK (skipped=8)
```

Windows skipped the symlink checks and the Python checks that require
the game or extracted data. The real-data assertion for
`140/144 manual rows matched` is pending execution on pc-gamer.
Git could not create `worktrees/warlords-T029/index.lock` (permission
denied), so the changes and this report are in the worktree.

Reviewer (Claude), 2026-12-09: **approve**. pc-gamer: npm test 56/56,
e2e 25/25 x3, Python OK, real-data test 140/144. critic-ui, critic-data
and critic-security approve. Claude updated `notes/units.md`. Remaining
should-fix items moved to T024.
