---
id: T226
title: Human Peasant final concept from option A
status: in_progress
implementer: claude
reviewer: claude
branch: claude/T226-peasant-concept
depends_on: [T223]
area: [art]
scope: [content/art/humans/peasant/**, tasks/T226-peasant-concept.md, tasks/T223-peasant-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
---

## Goal

The owner picked option A, Mão da Aldeia (Hub button, 2026-12-24): refine it
into `concept/character`, strict front in full detail, with its in-game
picture.

## Acceptance checks

- [ ] `concept/character` has `character-front.png` (2048 px, strict front,
      empty hands) and `in-game.png`, linked to `concept/option-a@v001`.
- [ ] More blue seen from above than in option A (T223).
- [ ] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner approves `concept/character`; then mark step `concept`.
