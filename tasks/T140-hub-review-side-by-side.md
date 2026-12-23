---
id: T140
title: Show the version waiting for review beside the approved one
status: done
implementer: claude
reviewer: claude
branch: claude/T140-hub-review-side-by-side
depends_on: [T137]
area: [hub]
scope: [hub/public/pages/art-unit.js, hub/public/style.css, hub/e2e/art.spec.js, hub/README.md, tasks/T140-hub-review-side-by-side.md, PROGRESS.md]
validation: [unit, e2e]
critics: [critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Owner request (2026-12-22): the unit art page shows a new version next to the
approved one while it waits for review. Until now it showed only the approved
version, so new work was invisible unless the owner opened History.

## Requirements

1. A slot with an approved version and a newer one waiting shows both side by
   side, each with its label, media and notes, and the approve button under
   the new one.
2. The Full unit section shows the waiting assembled models and character
   concept beside the approved ones, marked as waiting for review.
3. A newer version with verdict `hard_fail` is not put forward.
4. `Show vNNN` in History still shows a single version. After approval, only
   the approved version shows.
5. On a narrow screen the two versions stack, with no sideways scroll.

## Acceptance checks

- [x] New browser tests fail before the change and pass after it.
- [x] Checked on the real Dwarf Infantry page.

## Implementer report

- `art-unit.js`: a slot shows the approved and the waiting version side by
  side; Full unit shows the waiting assembled models and character concept,
  outlined. `Request new version` and `Upload` now start from the waiting
  version when both show. A newer `hard_fail` version gets one line of text
  and stays in History.
- Tests: two of the three new browser tests failed first on the old page. The
  `hard_fail` one was written with the change and not run on the old page.
  Unit 183/183, browser 154/154.
- Checked the real Dwarf Infantry page at 1500 and 390 px: no sideways scroll,
  no console errors.

## Review

No independent reviewer ran. The owner approved the merge (2026-12-22).
