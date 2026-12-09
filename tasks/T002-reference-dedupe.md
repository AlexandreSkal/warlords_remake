---
id: T002
title: Remove duplicate and wrongly matched records from the WBC2 reference
status: done
implementer: codex
reviewer: claude
branch: codex/T002-reference-dedupe
depends_on: []
validation: [unit]
critics: [critic-data, critic-ui]
max_attempts: 2
attempts: 2
needs_owner_approval: false
---

## Goal

Every record in the Hub reference appears once, records that share a name
are told apart, and manual stats attach to the right unit. The separate
"Manual unit tables" tab goes away once its data lives on the units.

## Context (review of the extracted data, 2026-12-08)

Counts from `reverse-engineering/extracted/` on `pc-gamer`:

1. **True duplicates in `units-merged.json`.** Five heroes appear twice
   with identical stats: Dwarf, Human, Wood Elf, Undead heroes (and the
   same pattern elsewhere). The game ships two `.arm` files with the same
   internal code, e.g. `AAHX.ARM` and `Adhx.arm` both hold code `ADHX`.
   `parse_units.py` emits one record per file.
2. **Wrong manual matching.** `parse_units.py` builds the manual lookup by
   lower-case name only (`manual.setdefault(name, ...)`), so:
   - units sharing a name across races (Catapult ×4, Battering Ram ×3,
     Wisp, Skeleton, ...) all get the first race's manual row;
   - two different units named Knight (`AHDX`: 150 hits, `AHJX`: 120 hits)
     both receive the same manual row;
   - 49 of 144 manual rows match nothing because the game names differ
     ("Dwarf Infantry" vs manual "Infantry", "ElvenHunter" vs
     "Elven Hunter", "Sorceror" vs "Sorcerer").
   The second letter of a unit code identifies the race (`AH..` Humans,
   `AD..` Dwarves, ...); derive the full map from the data, not by guess.
3. **Buildings with the same name are upgrade levels**, not duplicates
   (`BKP0`..`BKP4` = Palace levels; mines and towers likewise). Only level
   0 carries `races`. They are shown as identical names today.
4. **Not duplicates, keep as they are:** spells listed in two schools
   (Ring of Ice, Summon Guardian: different mana/modifier per school) and
   hero abilities owned by both a race and a class. The tables must show
   the school / owner next to the name so they read as distinct.

## Scope

- `reverse-engineering/scripts/parse_units.py`, `parse_buildings.py`
- `reverse-engineering/scripts/test_units.py`, `test_buildings.py` (new,
  with small fixtures under `reverse-engineering/scripts/fixtures/`)
- `hub/server/files.js`, `hub/public/app.js`, `hub/test/files.test.js`
- `hub/server/index.js` (only `validTarget` / reference feedback validation;
  added by the coordinator in round 2)
- `reverse-engineering/notes/units.md` (or the existing notes file for
  units/buildings: document the rules)

## Requirements

1. One unit record per internal code. When two files share a code, keep
   one record and list both source files in `files`. Report differing
   stats between them instead of dropping silently.
2. Manual matching is one-to-one and keyed by race plus normalised name
   (case, spaces, known prefixes like the race name). Unmatched manual rows
   and unmatched units are listed in the script output. No manual row is
   attached to two units.
3. Buildings get a `level` field (0 for the base) and inherit `races` from
   their base building. The Hub shows names as `Palace (level 2)`.
4. The Hub row label disambiguates shared names: spells `Name (School)`,
   abilities `Name (Owner)`.
5. Remove the "Manual unit tables" tab only if every manual row is now
   attached to a unit; otherwise keep it, showing only unmatched rows.
6. Codex has no game data on Windows: all script tests use fixtures. The
   reviewer regenerates `extracted/` on `pc-gamer` and reports the counts.

## Acceptance checks

- [x] Tests written first and failing: duplicate code → one record;
      same name in two races → each gets its own manual row; Knight case →
      no shared manual row; building level and inherited races.
- [x] `python3 -m unittest` in `reverse-engineering/scripts` and `npm test`
      in `hub/` pass.
- [ ] Reviewer on `pc-gamer`: regenerated `units-merged.json` has no
      duplicate codes; no manual row attached twice; Hub shows the new
      labels.

## Implementer report

- `reverse-engineering/scripts/parse_units.py` groups records by internal
  code, prints source conflicts and unmatched records, and attaches each
  manual row at most once. Race codes come from the construction config.
  A name collision requires an exact, unique hit-point match on both sides.
- `reverse-engineering/scripts/parse_buildings.py` assigns upgrade levels
  and inherits races from the same-name base record.
- `reverse-engineering/scripts/test_units.py`, `test_buildings.py`, and
  `fixtures/{Building.cfg,unit-manual.json}` exercise both parser CLIs with
  synthetic records and no game data.
- `hub/server/files.js` and `hub/test/files.test.js` cover the unmatched
  manual rows. `hub/public/app.js` hides the manual entry when all rows
  match and adds level, school, owner, and unit code to record labels.
- `reverse-engineering/notes/units.md` documents the matching rules.

Red runs before each implementation slice (output excerpts):

```text
FAIL: test_duplicate_code_keeps_sources_and_reports_stat_conflict
AssertionError: 2 != 1

FAIL: test_manual_rows_follow_race_and_normalized_name
AssertionError: '100' != '125'

FAIL: test_knight_manual_row_attaches_only_to_matching_hits
AssertionError: Lists differ: ['AHJX'] != ['AHDX']

FAIL: test_upgrade_levels_inherit_races_from_base_building
AssertionError: Lists differ: [None, None, None] != [0, 1, 2]

✖ lists only unmatched manual rows and retains them if merged data is missing
AssertionError [ERR_ASSERTION]: Expected values to be strictly deep-equal
actual: [ { name: 'Knight', Hits: '150', race: 'Humans' }, { name: 'Knight', Hits: '170', race: 'Humans' } ]
expected: [ { name: 'Knight', Hits: '170', race: 'Humans' } ]
```

Final fixture and Hub runs (output excerpts):

```text
python -m unittest -v test_units test_buildings
test_duplicate_code_keeps_sources_and_reports_stat_conflict ... ok
test_knight_manual_row_attaches_only_to_matching_hits ... ok
test_manual_rows_follow_race_and_normalized_name ... ok
test_upgrade_levels_inherit_races_from_base_building ... ok
Ran 4 tests in 0.543s
OK

npm.cmd test
ℹ tests 4
ℹ pass 4
ℹ fail 0
```

`node --check hub/public/app.js` passed. The requested full
`python -m unittest` run from `reverse-engineering/scripts` reported
`Ran 5 tests` and `FAILED (errors=1)`. The existing `test_combat` module
raises `FileNotFoundError` for `game-files/wbc2/Battlecry II.exe` during
discovery on Windows. All four fixture tests passed in that run.
Regeneration, real-data counts, and visual label verification remain for
review on `pc-gamer`.

Git could not create the worktree's `index.lock` because access was denied.
The escalation request was rejected, leaving the implementation, fixtures,
and report in the worktree pending commits.

### Changes round

- `parse_units.py`, `test_units.py`, and `fixtures/{Building.cfg,unit-manual.json}`
  use configured faction membership, preserve flattened manual indices per
  group, and diagnose unresolved collisions. The shared Catapult, Water
  Elemental, Engineer, and Elven Hunter fixture cases cover the revised
  matching rules.
- `parse_buildings.py` and `test_buildings.py` follow production upgrade
  edges and inherit construction races across renamed upgrades.
- `hub/server/files.js`, `hub/public/app.js`, and `hub/test/files.test.js`
  preserve unmatched row indices in table and comparison links, validate
  the name and group before hiding a match, and update reference labels and
  filters. The Reference index remains available with a malformed manual.
- `test_combat.py` and `test_xcr.py` discover under unittest and skip
  asset-dependent checks when their inputs are missing. The cipher
  round-trip still runs on Windows.
- `notes/units.md` documents the faction rules, chain rules, and each
  unmatched manual row in the supplied snapshot.

Red runs (output excerpts):

```text
ERROR: test_manual_rows_follow_race_and_normalized_name
KeyError: 'races'

FAIL: test_tied_knights_are_reported_without_a_match
AssertionError: "ambiguous Humans / knight: units=['AHDX', 'AHJX'] rows=[1]" not found

FAIL: test_upgrade_levels_inherit_races_from_base_building
AssertionError: Lists differ: [0, 0, 0] != [0, 1, 2]

FAIL: lists unmatched manual rows with stable indices and rejects stale matches
AssertionError [ERR_ASSERTION]: Expected values to be strictly deep-equal
Actual unmatched rows include Knight at index 0; expected only Veteran
at index 1 and Catapult at index 2.

ERROR: test_combat (unittest.loader._FailedTest.test_combat)
FileNotFoundError: .../game-files/wbc2/Battlecry II.exe
test_xcr.py: FileNotFoundError: .../game-files/wbc2/System.xcr
```

Green runs (output excerpts):

```text
python -m unittest -v
Ran 13 tests
OK (skipped=7)

npm.cmd test
tests 4
pass 4
fail 0

node --check public/app.js
(exit 0)
```

Applied the production matching logic to the supplied read-only
`Building-sections.cfg`, `manual-groups.json`, and `unit-codes.json`:
144 distinct codes, 144 manual rows, 128 matched rows on 107 units,
16 unmatched rows, and 37 unmatched units. Matches consist of 108
faction/name and 20 special-group/name matches. All 16 unmatched rows
lack a normalized name candidate. Zero rows need hit-point tie-breaking
in the supplied snapshot. The real exports have no hit points or binary
stats, so those checks use the fixtures and remain for regeneration on
pc-gamer. The Catapult gets four faction rows, Water Elemental gets
Allies with no faction assignment, Engineer gets Dark Dwarves, and Elven
Hunter gets Unlockable.

Open: feedback POST validation in `hub/server/index.js` still uses the
filtered array position. That file is outside Scope and needs explicit
authorization for the one-line change to use the flattened index.
The sandbox denied creation of the current worktree's Git index lock.
The verified changes and this report are in the worktree for the
coordinator to commit.

### Changes round 2

- `hub/server/index.js` validates manual feedback targets by the original
  `manual_index`. It uses the existing manual rows filtered by index, name,
  and race.
- `hub/test/files.test.js` posts feedback to a temporary Hub with synthetic
  rows. The API accepts row 1 after row 0 matches and rejects row 0 as an
  unmatched-manual target. A stale match from a different race leaves row 1
  available for feedback.

Red run (`node --test --test-name-pattern 'accepts feedback' test/files.test.js`):

```text
accepts feedback on the original manual index after an earlier row matches
AssertionError [ERR_ASSERTION]: Expected values to be strictly equal:
400 !== 201
tests 1
pass 0
fail 1
```

Green run (`npm.cmd test` in `hub/`):

```text
accepts feedback on the original manual index after an earlier row matches
tests 5
pass 5
fail 0
```

`py -m unittest -v` in `reverse-engineering/scripts/` returned
`No installed Python found!`. The sandbox blocked the temporary Python
download, and the approval request failed. The Python suite remains
unverified for this round.

Git could not create the worktree's `index.lock` (permission denied).
The code, test, and report are in the worktree for the coordinator to commit.

## Review

Reviewer (Claude), attempt 1, 2026-12-08: **request changes**.

Real-data regeneration on pc-gamer: 144 units (was 148), no duplicate
codes, no manual row attached twice, but only 78 of 144 manual rows
matched. Correction to the reviewer's notes given to the critics: AAEW
Water Elemental is tagged `Dark Dwarves`, not race None.

Fix (from critic-data and critic-ui):

1. **Blocking: race from the code letter is wrong.** `A` is both Dark
   Dwarves and the shared/allied group (`AA..`), `S` (siege/naval) and
   `C` (animals) are shared. Build `unit_code -> [races]` from the
   `[DEPENDENCIES]` / `[PRODUCTION]` sections of `Building.cfg` (e.g.
   `H/D/M/A ASCA`), store `races` (list) on units, never derive race from
   the letter. Shared units get `manual_by_race` (one manual row per race,
   still no row on two units). Rows in manual groups Allies, Fliers,
   Unlockable (and rows of a race that lists a shared unit) match by
   normalised name when unique. Normalise prefixes like `dwarven `.
2. **Blocking: match rate.** Report counts by reason after the fix; the
   only unmatched rows left must be explained in `notes/units.md`.
3. Fixtures must reflect real data: add a `[DEPENDENCIES]` block; tests:
   ASCA gets Humans and Dwarves Catapult rows; AAEW matches
   "Allies / Water Elemental" and is not Dark Dwarves; AABX Engineer is
   Dark Dwarves; "Unlockable / Elven Hunter" matches AEEX. Remove the
   invented `AHCX`/`ADCX` catapults (AHCX is Mercenary).
4. **Blocking: stable feedback indices.** Keep each manual row's original
   flattened index (`manual_index`) and use it in `/reference/manual/N`,
   `units.json#N`, and feedback validation; check name/race against the
   index so stale data does not hide rows. Test it.
5. Building levels from the upgrade chain in `[PRODUCTION]`, not equal
   names (Summoning Tower `BAS0..2`, Lightning Spire `BWL0..1`). Show
   "(level N)" only for N > 0 or chained buildings.
6. Hub labels: tab "Unmatched manual rows (N of TOTAL)", all-matched empty
   state; manual column "Manual group" instead of `race`; shared units
   "Shared (siege/naval)" / "Neutral (animal)"; a match flag + "only
   unmatched" filter on units; `files` shown as names; try/catch so a
   malformed reference file does not break the Reference index.
7. Print `ambiguous <key>: units=[...] rows=[...]` when hit points do not
   break a tie.
8. `test_combat.py`, `test_xcr.py`: `skipUnless` game files exist.
9. Update `notes/units.md` with the real race rule.

Status back to `review` with the new counts in the report.

Reviewer (Claude), round 2, 2026-12-09: real data on pc-gamer gives
128/144 manual rows matched, 144 units, no duplicate codes; ASCA has
4 races; AAEW is Allies; BAS0..2 levels with Daemons. Python 6 OK
(skips without game files), Hub 4/4.

Remaining: finding 4 (stable indices) in feedback validation.
`hub/server/index.js` is now in scope for that change only: validate
`reverse-engineering/extracted/units.json#N` against the original
`manual_index` (and name/race), with a test that a comment on original
row N still validates after row 0 is matched. Then status `review`.

Reviewer (Claude), round 3, 2026-12-09: **approve, merged**. critic-data
and critic-ui approve round 2; remaining findings moved to T013. Live
data regenerated on pc-gamer after the merge.
