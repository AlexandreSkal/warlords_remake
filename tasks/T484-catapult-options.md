---
id: T484
title: Three options of the Catapult
status: in_progress
implementer: claude
reviewer: claude
branch: claude/T484-catapult-options
depends_on: [T233]
area: [art]
scope: [content/art/dwarves/asca/**, art/concepts/dwarves/asca/**, art/pipeline/styles/dwarves.md, tasks/T484-catapult-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Owner request from the Hub Flow (2026-12-26): three versions of the WBC2 Catapult (ASCA)
with the fixed roles of T233: Fiel, Nosso estilo and Moderna.

## Acceptance checks

- [ ] `wbc2-details.md` lists every visible part; the prompts say what to do with each.
- [ ] `concept/option-a`, `-b`, `-c`, each with `sheet.png`, `in-game.png` and a
      title that starts with its role, checked against the list, in review.
- [ ] `node hub/server/art-cli.js validate` reports no problems.
