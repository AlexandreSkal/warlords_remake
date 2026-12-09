---
id: T013
title: Hub reference polish after the dedupe
status: done
implementer: codex
reviewer: claude
branch: codex/T013-hub-reference-polish
depends_on: [T011]   # same hub/public/app.js
area: [hub, data]
scope: [hub/e2e/**, hub/server/files.js, hub/server/index.js, hub/public/**, hub/test/**, hub/README.md, reverse-engineering/scripts/parse_buildings.py, reverse-engineering/scripts/parse_units.py, reverse-engineering/scripts/test_*.py, reverse-engineering/scripts/fixtures/**, reverse-engineering/notes/units.md, reverse-engineering/notes/buildings.md]
validation: [unit]
critics: [critic-ui, critic-data]
max_attempts: 2
attempts: 2
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Close the non-blocking findings left by the T002 review (round 2).

## Requirements

1. **Matched manual rows keep a page and a feedback target.** Look them up
   in the full list by `manual_index`; show "Matched to <name> (<code>)"
   with a link to the unit. Feedback on them validates.
2. Mines `BRC/BRG/BRM/BRS 0..2` (not in `[PRODUCTION]`): level from the
   trailing digit, with a test; no three identical "Gold Mine" rows.
3. Level label only when a name repeats inside a chain (no "Fortress 3
   (level 2)" or "Doomspire - Level 1 (level 0)").
4. Shared units list their races: "Shared (siege/naval): Humans, ...";
   race filter finds them.
5. `manual_by_race` shown as one section per group; comparison picker
   options come from it.
6. Malformed `units-merged.json` → try/catch and a `warning` for the UI,
   not a 500.
7. Hide `file` when `files` exists; readable column headers; rename
   "Only unmatched" to "Only units without a manual row"; unit detail
   shows the match and `files` like the table.
8. Warnings: differing `raw` between files with the same code, unknown
   faction letter, second upgrade parent.
9. Docs: `hub/README.md` (manual_index, unmatched-only tab, new fields);
   move building upgrade rules to `notes/buildings.md` (with the mine
   caveat); in `notes/units.md` add the 37 unmatched units summary and
   unverified alias candidates (Horned Skull / Skull of Sartek, Daemon
   Queen / Succubus). Remove stray blank lines in `test_combat.py`.
10. From the T008 review: feedback `<dialog>` gets an accessible name
    (`aria-labelledby` to its heading); "1 pending comment" singular/plural
    in the Update notice; `aria-current="page"` on the active menu item for
    sub-pages (e.g. `/tasks/T101`).
11. Front-end unit tests (`node --test`) for `rowName`, `referenceGroup`,
    `manualLabel`.

## Acceptance checks

- [x] Tests first and failing for 1, 2, 3, 6, 8, 10.
- [x] `npm test`, `python3 -m unittest` pass; reviewer regenerated data on pc-gamer.

## Implementer report

- Hub API and feedback validation in `hub/server/{files,index}.js`. Matched
  manual rows stay addressable by their original index. Malformed merged
  records return a warning and leave the manual available.
- Reference pages, comparison, and accessibility in
  `hub/public/{app.js,reference.js,index.html}`. Tests in
  `hub/test/{files.test.js,reference-ui.test.js}` and
  `hub/e2e/{reference,feedback,tasks}.spec.js`. Small merged-unit and
  scout fixtures in `hub/e2e/fixtures/` support the requested browser cases.
- Mine levels, label disambiguation, and extractor warnings in
  `reverse-engineering/scripts/{parse_buildings,parse_units}.py`.
  Fixture-backed checks in `test_buildings.py` and `test_units.py`.
  Removed the extra blank line in `test_combat.py`.
- Reference behavior and snapshot counts documented in `hub/README.md` and
  `reverse-engineering/notes/{buildings,units}.md`. Read-only snapshot
  check returned 128 matched manual rows and 37 unmatched unit records.

### Failing test excerpts

```text
accepts feedback on the original manual index after an earlier row matches
  400 !== 201
test_mine_levels_follow_the_known_suffix_without_production_edges
  Lists differ: [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0] != [0, 1, 2, 0, 1, 2, 0, 1, 2, 0, 1, 2]
test_levels_disambiguate_repeated_names_within_each_chain
  Items in the second set but not the first: BRG0, BRG1, BRG2, BKP0, BKP2
record names distinguish repeated building names and omit redundant levels
  + 'Fortress 3 (level 2)'
  - 'Fortress 3'
reference groups include the races of shared siege and naval units
  + 'Shared (siege/naval)'
  - 'Shared (siege/naval): Humans, Dwarves'
warns about malformed merged units while keeping manual rows available
  SyntaxError: Expected property name or '}' in JSON at position 1 (line 1 column 2)
test_second_upgrade_parent_is_reported_and_first_is_kept
  'second upgrade parent for BKP2: BZZ0 (keeping BKP1)' not found
test_duplicate_code_reports_raw_only_conflict
  'duplicate ADHX raw differs: first.arm, second.arm' not found
test_unknown_faction_in_dependencies_is_reported
  'unknown faction letter Z for AHDX' not found
the feedback dialog is labelled by its heading
  AssertionError [ERR_ASSERTION]: feedback dialog needs aria-labelledby
```

### Passing suites

```text
npm test (hub)
tests 35
pass 34
fail 0
skipped 1

Python 3.14.4 -m unittest -v (reverse-engineering/scripts)
Ran 18 tests
OK (skipped=7)
```

Windows skipped the symlink test. The seven Python skips require the
WBC2 executable, archives, or extracted files. The reviewer still needs
to regenerate real data and run those checks on pc-gamer.

### Blockers and open checks

- `npm run test:e2e` stopped before running tests because the Playwright
  command is unavailable. `npm ci` failed with `EACCES` fetching
  dependencies and the escalation request failed. The new browser cases
  passed syntax checks. Browser verification, including the pending-comment
  grammar and active menu assertions, is pending.
- Git could not create the linked worktree's `index.lock` (permission
  denied). All changes remain in the worktree for the coordinator.


### Changes round (attempt 1)

- `hub/public/app.js` saves changes to the Closed group's `open` attribute
  at the next microtask checkpoint. The previous `toggle` handler ran in a
  later browser task that a reload could discard. Mouse and keyboard
  interaction still use native `<details>` behavior.
- The existing reload test passed six times on Windows before the fix.
  A temporary Chromium regression test used the committed task fixtures,
  clicked Closed, checked that its state was saved after one microtask,
  then verified that the card was visible after reload. The browser test
  suite remains unchanged because `hub/e2e/` is outside Scope.

```text
Before fix: Closed is saved before the next browser task
Expected: "true"
Received: null
1 failed

After fix: Closed is saved before the next browser task
1 passed

npm test: 34 passed, 0 failed, 1 skipped
npm run test:e2e: 16 passed, 0 failed, 1 skipped
Python 3.14.3 -m unittest -v: Ran 18 tests, OK (skipped=7)
```

- The two Hub skips require Windows symlink privileges. The seven Python
  skips require WBC2 files. Chromium and dependencies installed using
  temporary paths, resolving the previous browser verification blocker.
- Git could not create the linked worktree's `index.lock` (permission
  denied). The app fix and this report remain in the worktree.

### Last changes round (attempt 2)

- `hub/public/app.js` restores `·` in comparison labels.
  `hub/e2e/reference.spec.js` asserts the restored label with the existing
  committed fixtures and checks that it still links to the original row.
- `reverse-engineering/notes/units.md` records the titan stat matches and
  unverified candidate pairs. `reverse-engineering/notes/buildings.md`
  explains the evidence for inferring mine levels from the code suffix.

```text
Before fix: npm run test:e2e -- --grep 'comparison picker'
Error: locator.selectOption: Test timeout of 30000ms exceeded.
  - did not find some options
  .selectOption({ label: 'Moss Sentinel · Rangers · Manual' });
1 failed

After fix: npm run test:e2e
ok the comparison picker links matched manual groups to their original rows
1 skipped
16 passed

npm test
tests 35
pass 34
fail 0
skipped 1

Python 3.14.3 -m unittest -v
Ran 18 tests
OK (skipped=7)
```

- Both Hub skips require Windows symlink privileges. The seven Python
  skips require local WBC2 files.
- Git could not create the linked worktree's `index.lock` (permission
  denied). The fixes and report remain in the worktree.

## Review

Reviewer (Claude), attempt 1, 2026-12-09: **request changes** (gate red).

On pc-gamer: `npm test` 35/35, Python OK (7 skipped), real data
regenerated (128/144 matched; Gold Mine BRG0..2 levels 0..2; parser now
warns that hero files AHHX/AUHX/AWHX differ in `raw`). But
`npm run test:e2e` has 1 failure that passes on `main`:

```
e2e/tasks.spec.js:3 > the task board groups tasks and restores Closed after a click and reload
  expect(card).toBeVisible() failed at line 21: Received hidden
```

After a click and reload, Closed is no longer restored open: a
regression from this branch (app.js / tasks.spec.js changes). Fix the
cause in the app (not by weakening the test). The e2e suite runs on
Windows too: `npx playwright install chromium` with network, then
`npm run test:e2e`; run it before setting `review`.

Reviewer (Claude), attempt 2, 2026-12-09: **request changes** (last
round). Gates green on pc-gamer (npm test 35/35, e2e 17/17 x3, Python
OK). critic-ui and critic-data:

1. **Blocking:** `hub/public/app.js:176` the separator `·` became `?`
   (`name + ' ? ' + ...`), an encoding loss on Windows, and
   `hub/e2e/reference.spec.js:57` now expects `?`. Restore `' · '` in
   both; check the whole diff for other non-ASCII characters turned
   into `?` (main is clean).
2. Notes (small, in scope): `notes/units.md` - the 12 unmatched manual
   rows are titans (`Type: Titan`, stats equal to faction `AT?X`);
   Horned Skull is `AMMX` (Minotaur Shaman) and Skull of Sartek is
   `ATMX`; by stats Salamander ~ Hydra (`AVDX`) and Succubus ~ Daemon
   Queen (`AVIX`); mark all these pairs as unverified in code.
   `notes/buildings.md` - mine level from the code digit is inferred
   (hits 400/500/600, same armour); say so.
3. `hub/e2e/**` added to this task's scope (it was edited).

Everything else from the two reports goes to a follow-up task.

Reviewer (Claude), 2026-12-09: **approve**. Round 3 on pc-gamer: npm test
35/35, e2e 17/17 x3, Python OK (7 skipped). Encoding scan: no non-ASCII
character lost; `·` restored in `app.js:176` and the e2e. Notes match the
critic-data findings. Remaining findings moved to T014.
