---
id: T195
title: Dwarf Crossbow final concept from option B
status: review
implementer: claude
reviewer: claude
branch: claude/T195-dwarf-crossbow-concept
depends_on: [T188]
area: [art]
scope: [content/art/dwarves/dwarf-crossbow/**, tasks/T195-dwarf-crossbow-concept.md, tasks/T188-dwarf-crossbow-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on: owner
owner_action: Approve concept/character v003 of the Dwarf Crossbow in the Hub, or ask for a new version
---

## Goal

The owner picked option B, Caçador da Montanha (Hub button, 2026-12-24): refine
it into `concept/character`, strict front in full detail, with its in-game
picture.

## Acceptance checks

- [x] `concept/character` v003 has `character-front.png` (2048 px, strict
      front, empty hands) and `in-game.png`, linked to `concept/option-b@v001`.
- [x] Same height in the picture as the approved Infantry, Runner and Smith.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner approves `concept/character` v003; then mark step `concept`.

## Implementer report

- Changed from option B: natural proportions of the Infantry, plain boots,
  matted greyer sheepskin, level hat without brown blotches, fewer bolts.
- Hands are empty: the crossbow is its own piece in the next step. It is seen
  in the game picture; its design is in `concept/option-b` v001 `sheet.png`.
- In step `gear` the hat, the quiver with its bolts and the crossbow come off
  the body. The hat covers the hair and the top of the head, so the T-pose
  needs a drawn scalp. The knife can stay on the body.
- A little fine texture is left on the shirt; take care of it in the T-pose.

## Review

Self-review by Claude; no independent reviewer ran.
