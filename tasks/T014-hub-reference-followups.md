---
id: T014
title: Hub reference follow-ups from the T013 review
status: done
implementer: codex
reviewer: claude
branch: codex/T014-hub-reference-followups
depends_on: [T013]   # same hub/public/app.js and parsers
area: [hub, data]
scope: [hub/server/files.js, hub/server/index.js, hub/public/**, hub/test/**, hub/e2e/**, hub/README.md, reverse-engineering/scripts/parse_buildings.py, reverse-engineering/scripts/parse_units.py, reverse-engineering/scripts/test_*.py, reverse-engineering/scripts/fixtures/**]
validation: [unit, e2e]
critics: [critic-ui, critic-data]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Close the non-blocking findings from the T013 review (critic-ui and
critic-data).

## Requirements

### UI

1. Breadcrumb of a matched manual row reads "Manual rows" (not the unit
   group).
2. Feedback on a manual row targets `manual_by_race.<group>` of the unit
   it matched; it validates on the server.
3. Hide the empty state when a data warning is shown.
4. e2e with a real malformed fixture (not a mocked response) shows the
   warning.
5. `tasks.spec`: wait for the board to load after reload instead of a
   fixed timeout.
6. Comparison picker groups options with `<optgroup>` by source.

### Data

7. Titans: the 12 unmatched manual rows (`Type: Titan`) match faction
   codes `AT?X` by stats. Target: 140 of 144 manual rows matched; test it.
8. Dedupe: when two files give the same code, prefer the file whose
   lowercase stem equals the code; keep the others in `raw_by_file`
   (cases AHHX, AUHX, AWHX); test it.
9. Warnings start with a stable prefix (`[units]`, `[buildings]`).
10. Tests for mines `BR?0..2` levels and for a duplicate `manual_index`
    warning.
11. `hub/README.md` documents the reference API fields
    (`manual_index`, `manual_by_race`, `raw_by_file`, warnings).

## Validation

- `cd hub && npm test && npm run test:e2e`
- `python -m unittest discover reverse-engineering/scripts`
- Files stay UTF-8; no non-ASCII character replaced by `?`.

## Implementer report

- `hub/public/app.js`, `hub/server/files.js`, and `hub/server/index.js`
  update the manual breadcrumb, feedback targets, reference warnings,
  comparison picker, and display of alternate raw data.
- `hub/e2e/hub-fixture.js`, `hub/e2e/reference.spec.js`,
  `hub/e2e/reference-malformed.spec.js`,
  `hub/e2e/fixtures/reference-malformed/units-merged.json`, and
  `hub/e2e/tasks.spec.js` cover real malformed data, manual feedback,
  picker groups, and board readiness after reload.
- `hub/test/files.test.js` covers warning prefixes and duplicate manual
  indices. `hub/README.md` describes the reference API fields.
- `reverse-engineering/scripts/parse_units.py` matches faction titans on
  hits and the available combat, speed and damage stats. Canonical
  filename stems take precedence during deduplication, with alternate
  records preserved in `raw_by_file`.
- `reverse-engineering/scripts/parse_buildings.py` prefixes the upgrade
  parent warning. `test_buildings.py`, `test_units.py`, and
  `fixtures/titan-manual.json` under `reverse-engineering/scripts/`
  cover mine levels, warnings, canonical hero sources and titan matches.

Failing test output (excerpts):

```text
FAIL: test_titans_match_by_faction_and_hits_when_names_differ
AssertionError: {'ATDX': [], 'ATFX': [], 'ATHX': [], 'ATVX': []} != {'ATHX': ['Humans'], 'ATDX': ['Dwarves'], 'ATVX': [], 'ATFX': []}
After adding combat to the fixture: ATHX was still unmatched with two same-hits candidates.

FAIL: test_duplicate_code_prefers_its_own_filename_and_keeps_alternate_bytes
AssertionError: 'AAHX.ARM' != 'ahhx.arm'
AssertionError: 'AAHX.ARM' != 'auhx.arm'
AssertionError: 'AAHX.ARM' != 'awhx.arm'

a matched manual row still opens, links to its unit, and accepts feedback
Expected target: {"field":"manual_by_race.Rangers","path":"reverse-engineering/extracted/units-merged.json#0"}
Received target: {"field":null,"path":"reverse-engineering/extracted/units.json#0"}

unreadable merged units show only the data warning
Locator: getByText('This file has no records yet.')
Expected: 0
Received: 1

the comparison picker links matched manual groups to their original rows
Locator: getByRole('combobox', { name: 'Reference unit' }).locator('optgroup')
Expected: 3
Received: 0

warns about duplicate manual indices and keeps the first valid match
AssertionError [ERR_ASSERTION]: The "string" argument must be of type string. Received type undefined (undefined)

warns about malformed buildings with a stable dataset prefix
SyntaxError: Expected property name or '}' in JSON at position 1 (line 1 column 2)
warns about malformed merged units while keeping manual rows available
The input did not match the regular expression /^\[units\].*units-merged\.json/.

Parser prefix checks: FAILED (failures=3)
Received "warning:" instead of "[units]" or "[buildings]".
```

Passing test output:

```text
npm test
tests 37
pass 36
fail 0
skipped 1

npm run test:e2e
1 skipped
16 passed (11.3s)

python -m unittest discover reverse-engineering/scripts
Ran 19 tests
OK (skipped=7)
```

- Each Hub suite skipped its Windows symlink case. Seven Python tests
  skipped because the local game or extracted data was unavailable.
- The reviewer will verify the 140/144 match count on pc-gamer.
- The sandbox denied creation of the linked worktree's Git
  `index.lock`. The changes and this report remain in the worktree.

Reviewer (Claude), 2026-12-09: **approve**. pc-gamer: npm test 37/37,
e2e 17/17 x3, Python OK; real data 140/144 manual rows matched. UTF-8
intact. critic-ui and critic-data approve with no blocking findings.
Claude updated `notes/units.md` (dedupe rule, titans, 140/144). The
should-fix items go to T029.
