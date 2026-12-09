---
id: T002
title: Remove duplicate and wrongly matched records from the WBC2 reference
status: todo
implementer: codex
reviewer: claude
branch: codex/T002-reference-dedupe
depends_on: []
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

- [ ] Tests written first and failing: duplicate code → one record;
      same name in two races → each gets its own manual row; Knight case →
      no shared manual row; building level and inherited races.
- [ ] `python3 -m unittest` in `reverse-engineering/scripts` and `npm test`
      in `hub/` pass.
- [ ] Reviewer on `pc-gamer`: regenerated `units-merged.json` has no
      duplicate codes; no manual row attached twice; Hub shows the new
      labels.

## Implementer report

## Review
