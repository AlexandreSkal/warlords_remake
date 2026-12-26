---
id: T427
title: Three options of the Dwarf Eyrie, Original (WBC2)
status: in_progress
implementer: claude
reviewer: claude
branch: claude/T427-eyrie-options
depends_on: [T233, T369, T372]
area: [art]
scope: [content/art/dwarves/eyrie/**, art/concepts/dwarves/eyrie/**, tasks/T427-eyrie-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: none
owner_action: none
---

## Goal

Owner request from the Hub Flow (2026-12-25): three versions of the WBC2 Eyrie (BAE0) with the fixed
roles of T233, in the building style `wbc2`. Level 1 only; levels 2 and 3 must follow on the same plot.

## Acceptance checks

- [ ] Scale guide from plain blocks in the game camera (`scale/blockout.py`), used by every option.
- [ ] `wbc2-details.md` lists every visible part; the prompts say what to do with each.
- [ ] `concept/option-a`, `-b`, `-c`, each with `sheet.png`, `in-game.png` and a title that starts
      with its role, checked against the list, in review.
- [ ] `node hub/server/art-cli.js validate` reports no problems.
