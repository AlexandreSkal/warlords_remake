---
id: T014
title: Hub reference follow-ups from the T013 review
status: todo
implementer: codex
reviewer: claude
branch: codex/T014-hub-reference-followups
depends_on: [T013]   # same hub/public/app.js and parsers
area: [hub, data]
scope: [hub/server/files.js, hub/server/index.js, hub/public/**, hub/test/**, hub/e2e/**, hub/README.md, reverse-engineering/scripts/parse_buildings.py, reverse-engineering/scripts/parse_units.py, reverse-engineering/scripts/test_*.py, reverse-engineering/scripts/fixtures/**]
validation: [unit, e2e]
critics: [critic-ui, critic-data]
max_attempts: 2
attempts: 0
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
