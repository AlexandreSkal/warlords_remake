---
id: T190
title: Dwarven Smith option A with two short hammers
status: review
implementer: claude
reviewer: claude
branch: claude/T190-dwarven-smith-two-hammers
depends_on: [T181]
area: [art]
scope: [content/art/dwarves/dwarven-smith/**, tasks/T190-dwarven-smith-two-hammers.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on: owner
owner_action: Approve concept/option-a v002 of the Dwarven Smith in the Hub, or ask for a new version
---

## Goal

Owner request (Hub button, 2026-12-23), a new version of `concept/option-a`
from v001: "mude o martelo na mao dele, coloque dois como e no modelo original
do wbc2, e de cabo menor". Change nothing else.

## Acceptance checks

- [x] `concept/option-a` v002 has `sheet.png` and `in-game.png`, based on v001.
- [x] One hammer in each hand, WBC2 block head, haft much shorter than v001.
- [x] The man, clothes, cameras and scene are those of v001.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner approves v002.

## Implementer report

- WBC2 shows one hammer and a short bar in the other hand; the owner asked for
  two hammers, so both hands hold the same hammer.
- In the game picture the smith with the beam has both hammers on his belt.
- `concept/character` v003 (T187) was made from v001: empty hands, so its front
  still fits, but its `in-game.png` shows one hammer. After the approval, make
  its game picture again, and draw the hammer of v002 in the step `gear`.

## Review

Self-review by Claude; no independent reviewer ran.
