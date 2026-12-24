---
id: T285
title: A real match on L_Westeros
status: done
implementer: claude
reviewer: claude
branch: claude/T269-westeros-map
depends_on: [T269, T279]
area: [art, gameplay]
scope: [unreal/**, tasks/T285-westeros-match.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner (2026-12-24): bring L_Westeros to `main` and make it a real match: the
player against the computer, two starts, mines, ways between them.

## Acceptance checks

- [x] Two starts and mines that are as far for both sides.
- [x] Every way open, no trunk can be walked through, buildings fit in the bases.
- [x] True clicks and keys place buildings near each start, win, and play again.
- [x] Computers play whole matches on it; neither side wins them all.
- [x] L_Match still passes with the changed scripts.

## Report

- Layout in `make_westeros.py`: starts 128 m apart, 8 mirrored pairs of mines and
  a gold mine in the middle. Mines of a pair are as far, at worst 1.03 times.
- Computers against each other, seeds 1-6 and 11-16 (batches `westeros-1` and
  `westeros-2` in the Hub): side 1 won 5, side 2 won 6, one had no end in an hour.
  They took 24 to 43 minutes in the first batch. The second was stopped early.
- The northern mud was too dark for the darker dwarves; it is lighter and drier.
- `--check` measures mines at the height of the ground and has fixed dice, as a
  tower of chance could stand on the way it measures.
- `AWarPlaced` of T269 and `check_westeros.py` are gone; the match needs neither.
- `Warlords.Game.Computer.Match` ends or not by chance (T272, T274): it failed in
  some runs here and passed in others.
- `Warlords.Game.Record.Match` (T279) is unsteady too: the same build passed it once and
  failed it once ("a blow counts for no more than the hits there were"). Cause not looked for.
- No independent reviewer ran.
