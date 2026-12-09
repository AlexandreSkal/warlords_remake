---
id: T013
title: Hub reference polish after the dedupe
status: todo
implementer: codex
reviewer: claude
branch: codex/T013-hub-reference-polish
depends_on: [T011]   # same hub/public/app.js
area: [hub, data]
scope: [hub/server/files.js, hub/server/index.js, hub/public/**, hub/test/**, hub/README.md, reverse-engineering/scripts/parse_buildings.py, reverse-engineering/scripts/parse_units.py, reverse-engineering/scripts/test_*.py, reverse-engineering/scripts/fixtures/**, reverse-engineering/notes/units.md, reverse-engineering/notes/buildings.md]
validation: [unit]
critics: [critic-ui, critic-data]
max_attempts: 2
attempts: 0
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

- [ ] Tests first and failing for 1, 2, 3, 6, 8, 10.
- [ ] `npm test`, `python3 -m unittest` pass; reviewer regenerates data.

## Implementer report

## Review
