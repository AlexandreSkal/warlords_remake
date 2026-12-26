---
id: T481
title: Three options of the Dwarf College, Original (WBC2)
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T481-college-options
depends_on: [T233, T369, T420]
area: [art]
scope: [content/art/dwarves/college/**, art/concepts/dwarves/college/**, tasks/T481-college-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Owner request from the Hub Flow (2026-12-26): three versions of the WBC2 College (BPCL) with the
fixed roles of T233, in the building style `wbc2`. Level 1 only: it has no other level.

## Acceptance checks

- [ ] Scale guide from plain blocks in the game camera (`scale/blockout.py`), used by every option.
- [ ] `wbc2-details.md` lists every visible part; the prompts say what to do with each.
- [ ] `concept/option-a`, `-b`, `-c`, each with `sheet.png`, `in-game.png` and a title that starts
      with its role, checked against the list, in review.
- [ ] `node hub/server/art-cli.js validate` reports no problems.
