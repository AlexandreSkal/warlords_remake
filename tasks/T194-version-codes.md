---
id: T194
title: Version ids that say which option they come from
status: done
implementer: claude
reviewer: claude
branch: claude/T194-version-codes
depends_on: [T148]
area: [hub, art]
scope: [hub/**, content/art/**/art.json, art/pipeline/README.md, tasks/T194-version-codes.md, PROGRESS.md]
validation: [unit, e2e]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner request (2026-12-24): a version name must keep the reference of the option
it started from, like VA01, VB01, VC01, VA02, "as if the version were also an ID",
instead of only v003.

## Decisions

- The code is a second id beside `vNNN`, not a rename: folders, links between
  versions, media outside git and other open branches depend on `vNNN`.
- It is written in `art.json` once, so deleting or linking never changes it.
- Options and the final concept share one count per letter; other items count
  for themselves and inherit the letter. No option behind it: no code.

## Acceptance checks

- [x] `hub/test/version-codes.test.js` failed before the change and passes.
- [x] Unit and browser tests of the Hub pass.
- [x] Existing units have their codes and `art-cli.js validate` finds no problems.

## Implementer report

Branches opened before this one add versions without a code; the next write of
that unit, or `art-cli.js codes`, fills them.

## Review

Self-review by Claude; no independent reviewer ran.
