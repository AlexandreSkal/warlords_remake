---
id: T336
title: Three options of the Crystal Mine
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T336-crystal-mine-options
depends_on: [T231, T233]
area: [art]
scope: [content/art/common/crystal-mine/**, art/concepts/common/crystal-mine/**, tasks/T336-crystal-mine-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
---

## Goal

Owner request from the Hub Flow (2026-12-25): three versions of the WBC2 Crystal Mine
(BRC0, level 1) with the fixed roles of T233: Fiel, Nosso estilo and Moderna. Second of the
four mines to be drawn, one family with the Gold Mine.

## Acceptance checks

- [x] Scale guide from plain blocks in the game camera, checked against the sprite.
- [x] `wbc2-details.md` lists every visible part; the prompts say what to do with each.
- [ ] `concept/option-a`, `-b`, `-c`, each with `sheet.png`, `in-game.png` and a
      title that starts with its role, checked against the list, in review.
- [ ] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner picks one option.
