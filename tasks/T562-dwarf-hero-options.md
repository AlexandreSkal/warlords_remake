---
id: T562
title: Three options of the Dwarf Hero
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T562-dwarf-hero-options
depends_on: [T233]
area: [art]
scope: [content/art/dwarves/dwarf-hero/**, art/concepts/dwarves/dwarf-hero/**, art/pipeline/styles/dwarves.md, tasks/T562-dwarf-hero-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Owner request from the Hub Flow (2026-12-27): three versions of the WBC2 Dwarf Hero (ADHX) with the
fixed roles of T233: Fiel, Nosso estilo and Moderna.

## Acceptance checks

- [ ] `wbc2-details.md` lists every visible part; the prompts say what to do with each.
- [ ] `concept/option-a`, `-b`, `-c`, each with `sheet.png`, `in-game.png` and a
      title that starts with its role, checked against the list, in review.
- [ ] `node hub/server/art-cli.js validate` reports no problems.
