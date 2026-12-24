---
id: T187
title: Dwarven Smith final concept from option A
status: review
implementer: claude
reviewer: claude
branch: claude/T187-dwarven-smith-concept
depends_on: [T181]
area: [art]
scope: [content/art/dwarves/dwarven-smith/**, tasks/T187-dwarven-smith-concept.md, tasks/T181-dwarven-smith-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on: owner
owner_action: Approve concept/character v003 of the Dwarven Smith in the Hub, or ask for a new version
---

## Goal

The owner picked option A, Mestre da Forja (Hub button, 2026-12-23): refine it
into `concept/character`, strict front in full detail, with its in-game picture.

## Acceptance checks

- [x] `concept/character` v003 has `character-front.png` (2048 px, strict
      front, empty hands) and `in-game.png`, linked to `concept/option-a@v001`.
- [x] Same height in the picture as the approved Infantry and Runner.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner approves `concept/character` v003; then mark step `concept`.

## Implementer report

- Changed from option A: no crackle on the leather, natural forearms, plain
  boots of the Infantry, shorter hammer haft (about 45 cm), duller blue.
- Hands are empty because the hammer is its own piece in the next step, with
  the tongs (they hang behind the belt, seen in the game picture).
- What worked: the approved Infantry front attached as the reference for
  proportions and surface, option A only for the man and his clothes.
- A little fine texture is left on the blue shirt; take care of it in the
  T-pose, which is the picture Tripo uses.

## Review

Self-review by Claude; no independent reviewer ran.
