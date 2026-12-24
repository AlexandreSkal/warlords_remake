---
id: T205
title: RuneLord final concept from option A
status: review
implementer: claude
reviewer: claude
branch: claude/T205-runelord-concept
depends_on: [T201]
area: [art]
scope: [content/art/dwarves/runelord/**, tasks/T205-runelord-concept.md, tasks/T201-runelord-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on: owner
owner_action: Approve concept/character v003 (VA02) of the RuneLord in the Hub, or ask for a new version
---

## Goal

The owner picked option A, Ancião das Runas (Hub button, 2026-12-24): refine it
into `concept/character`, strict front in full detail, with its in-game
picture.

## Acceptance checks

- [x] `concept/character` v003 (VA02) has `character-front.png` (2048 px,
      strict front, empty hands) and `in-game.png`, linked to
      `concept/option-a@v001`.
- [x] Same body height in the picture as the approved Infantry.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner approves `concept/character` v003; then mark step `concept`.

## Implementer report

- Changed from option A: build of the Infantry, real ring mail, greaves apart
  from the boots, broader sash.
- The staff head changed on purpose: its wings rise in a V, because in option A
  it read as a hammer, close to the Smith. `staff.png` in the same version shows
  it. If the owner prefers the old head, redo `staff.png` and `in-game.png`; the
  front does not change.
- The first front was as tall and slim as a human; the second is the one used.
- In the game picture everything right of the RuneLords is the option A picture:
  the new drawing had bent the anvils on the shields. The staff of the middle
  RuneLord has a bigger head than the others.
- In step `gear` the staff comes from `staff.png`; the tablet covers the middle
  braid, so decide there if it stays on the body. The back of the sash is in
  `concept/option-a` v001 `sheet.png`.

## Review

Self-review by Claude; no independent reviewer ran.
