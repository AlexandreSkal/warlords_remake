---
id: T029
title: Reference feedback targets and tests polish (T014 review)
status: todo
implementer: codex
reviewer: claude
branch: codex/T029-reference-feedback-polish
depends_on: [T028]   # same hub/public/app.js
area: [hub, data]
scope: [hub/public/**, hub/server/index.js, hub/server/files.js, hub/test/**, hub/e2e/**, reverse-engineering/scripts/parse_units.py, reverse-engineering/scripts/test_units.py]
validation: [unit, e2e]
critics: [critic-ui, critic-data]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Close the should-fix findings from the T014 review.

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

## Validation

`cd hub && npm test && npm run test:e2e`; Python tests. Files stay UTF-8.
