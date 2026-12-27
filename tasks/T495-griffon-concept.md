---
id: T495
title: Final concept of the Griffon from option A
status: in_progress
implementer: claude
reviewer: claude
branch: claude/T495-griffon-concept
depends_on: [T492]
area: [art]
scope: [content/art/dwarves/aari/**, art/concepts/dwarves/aari/**, art/pipeline/styles/dwarves.md, tasks/T495-griffon-concept.md, tasks/T492-griffon-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: approve concept/character in the Hub, or ask for changes
---

## Goal

The owner picked option A, Fiel: Juba Azul e Asas Creme (VA01, Hub button, 2026-12-26):
refine it into `concept/character`, strict front in full detail, with its in-game picture.

## Acceptance checks

- [ ] `concept/character` has `character-front.png` (2048 px, strict front, white) and
      `in-game.png`, linked with `--from concept/option-a@v001`.
- [ ] All 22 parts of `wbc2-details.md` are there; no detail of VA01 is lost.
- [ ] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner approved `concept/character`; then mark step `concept`.
