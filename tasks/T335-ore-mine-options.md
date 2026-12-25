---
id: T335
title: Three options of the Ore Mine
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T335-ore-mine-options
depends_on: [T231, T233, T328]
area: [art]
scope: [content/art/common/ore-mine/**, art/concepts/common/ore-mine/**, tasks/T335-ore-mine-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Owner request from the Hub Flow (2026-12-25): three versions of the WBC2 Ore Mine
(BRM0, level 1) with the fixed roles of T233: Fiel, Nosso estilo and Moderna. One of the
four mines of `common`; the owner chose the Moderna Gold Mine (VC01) in T328.

## Acceptance checks

- [x] Scale guide from plain blocks in the game camera, checked against the sprite.
- [x] `wbc2-details.md` lists every visible part; the prompts say what to do with each.
- [ ] `concept/option-a`, `-b`, `-c`, each with `sheet.png`, `in-game.png` and a
      title that starts with its role, checked against the list, in review.
- [ ] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner picks one option.
