---
id: T149
title: Less text on the art cards, the rest behind Details
status: review
implementer: claude
reviewer: claude
branch: claude/T149-art-card-text
depends_on: [T148]
area: [hub, docs]
scope: [hub/public/**, hub/e2e/**, hub/test/**, hub/README.md, content/AGENTS.md, tasks/T149-art-card-text.md, PROGRESS.md]
validation: [unit, e2e, manual]
critics: [critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Owner request (2026-12-24): the art cards show too much text (provider,
soft_fail reasons, prompts). Keep only what helps a person judge the picture
and put the rest behind one button, sorted by subject.

## Requirements

1. Beside the picture: name, version and state, one short line on what it is,
   the approved version when another one shows, and open requests. Nothing else.
2. A Details button opens everything recorded, in this order: about,
   inspiration and origin, points to watch, requests, files, how it was made.
   The prompt and raw data stay folded.
3. Plain words instead of `soft_fail` and field names.
4. The same on the unit page, the comparison and the genealogy panel.
5. No recorded data is removed or changed.

## Acceptance checks

- [x] New tests fail before the change and pass after it.
- [x] Checked on the real Dwarf Infantry, wide and narrow.

## Implementer report

- `art-text.js` picks the short line and sorts the record; `components/art-details.js`
  draws the dialog, used by the unit page and the genealogy panel. The
  comparison shows the short line only.
- Upload and Delete slot moved into one folded "Upload or delete".
- Tests written first: 2 unit and 6 browser tests failed before the change.
  Unit 197/197, browser 163/163.
- Real Dwarf Infantry checked at 1500 and 390 px. A long version label made
  the page 16 px too wide on a phone; fixed and measured at 0. The browser test
  added for it also passes without the fix, so it does not prove it.
- No manifest was changed. The texts stay in English as recorded.

## Review

No independent reviewer ran. Waiting for the owner to approve the merge.
