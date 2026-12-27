---
id: T568
title: The picture of the Harpy on the cards of the match
status: review
implementer: claude
reviewer: claude
branch: claude/T568-harpy-card-picture
depends_on: [T566]
area: [art]
scope: [content/art/dwarves/aaha/**, content/ui/pictures/**, tasks/T568-harpy-card-picture.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve picture/card v001 (VA01) of the Harpy in the Hub, or say what to change; the approval puts it in the game.
---

## Goal

Owner, in chat (2026-12-27): the Harpy in Unreal is approved, go on to the picture of her card, which shows only "Ha".

## Acceptance checks

- [x] Made from her 3D model, in a pose and from a side close to the WBC2 icon `AAHA`; clear at 60 pixels
- [x] In the Hub as `picture/card` v001, for review
- [ ] Owner approves it; then `content/ui/pictures/harpy.png` is there and her card in a match shows it

## Implementer report

`node hub/server/picture-cli.js dwarves aaha --clip attack --at 0.7 --turn 255 --up 8`. The WBC2 icon stands upright with
the wings spread low; her flights lie forward, only that moment of the attack stands so. Differences: one leg is bent,
and the colours are those of her approved model.

## Review

Self-review by Claude; no independent reviewer ran.
