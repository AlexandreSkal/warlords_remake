---
id: T334
title: Three options of the Quarry
status: in_progress
implementer: claude
reviewer: claude
branch: claude/T334-quarry-options
depends_on: [T231, T233, T328]
area: [art]
scope: [content/art/common/quarry/**, art/concepts/common/quarry/**, tasks/T334-quarry-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Pick one of the three options of the Quarry in the Hub.
---

## Goal

Owner request from the Hub Flow (2026-12-25): three versions of the WBC2 Quarry (BRS0,
level 1) with the fixed roles of T233: Fiel, Nosso estilo and Moderna. Second of the four
mines, same family as the Gold Mine (owner's choice there: VC01, Moderna).

## Acceptance checks

- [x] Scale guide from plain blocks in the game camera, checked against the sprite.
- [x] `wbc2-details.md` lists every visible part; the prompts say what to do with each.
- [ ] `concept/option-a`, `-b`, `-c`, each with `sheet.png`, `in-game.png` and a
      title that starts with its role, checked against the list, in review.
- [ ] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner picks one option.
