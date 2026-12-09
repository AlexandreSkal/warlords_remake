---
id: T029
title: Reference feedback, sounds and tests polish (T014 and T028 reviews)
status: todo
implementer: codex
reviewer: claude
branch: codex/T029-reference-feedback-polish
depends_on: [T028]   # same hub/public/app.js
area: [hub, data]
scope: [hub/public/**, hub/server/index.js, hub/server/files.js, hub/test/**, hub/e2e/**, reverse-engineering/scripts/parse_units.py, reverse-engineering/scripts/test_units.py, reverse-engineering/scripts/build_sounds.py, reverse-engineering/scripts/test_sounds.py, reverse-engineering/scripts/fixtures/sounds/**]
validation: [unit, e2e]
critics: [critic-ui, critic-data, critic-security]
max_attempts: 2
attempts: 0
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
