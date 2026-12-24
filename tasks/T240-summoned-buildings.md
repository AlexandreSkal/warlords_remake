---
id: T240
title: Wall of Thorns, Black Portal and Circle of Power in Common
status: done
implementer: claude
reviewer: claude
branch: claude/T240-summoned-buildings
depends_on: [T238]
area: [hub, art, docs, reverse-engineering]
scope: [hub/**, reverse-engineering/**, art/pipeline/README.md, PROGRESS.md, tasks/T240-summoned-buildings.md]
validation: [unit, e2e]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: false
---

## Goal

Owner (2026-12-24): find the three summoned buildings the manual names and our
data does not, and put them in Common too.

## Context

- `BWBR`, `BMBP`, `BMCP` are in `GameData.xcr` as old 1700-byte records, which
  the parser skipped. `FUN_00417270` copies the fields we read from the same
  offsets as in the 200-byte ones.
- Six more are skipped, listed in `reverse-engineering/notes/buildings.md`. One,
  `BZPY` Pyramid (Ruin), is under Quests in `Building.cfg`, with the Shrine and
  the Mausoleum.

## Acceptance checks

- [x] Tests failed before the change and pass after it.
- [x] The 188 records we had did not change.
- [x] The three are in Common, and the orders of a run say what they are.

## Implementer report

- `parse_buildings.py` reads these three old records. `buildings.json`, three
  icons and `sounds.json` were rebuilt in a scratch folder, compared, then copied
  to the primary checkout: three new records, the others equal.
- The four summoned ones share a section, "Summoned buildings" (T238 had "Summoned
  walls"), and one table of orders, `summoned` in `art-flow.js`.
- Choice of ours, WBC2 does not say: the stages, and that the animation runs
  backwards when the magic ends.
- After: 5 parser tests, 255 unit, 196 e2e pass. Seen with the real data at phone
  size.
- By mistake the first edits went into the worktree of another session (T239);
  they were moved here and only they were undone there.
- No run was started with a real Claude. No independent reviewer ran.
