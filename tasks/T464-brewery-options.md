---
id: T464
title: Three options of the Dwarf Brewery, Original (WBC2)
status: in_progress
implementer: claude
reviewer: claude
branch: claude/T464-brewery-options
depends_on: [T233, T369, T420]
area: [art]
scope: [content/art/dwarves/brewery/**, art/concepts/dwarves/brewery/**, tasks/T464-brewery-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
---

## Goal

Owner request from the Hub Flow (2026-12-26): three versions of the WBC2 Brewery (BPBR) with the
fixed roles of T233, in the building style `wbc2`. Level 1 only: it has no other level.

## Acceptance checks

- [ ] Scale guide from plain blocks in the game camera (`scale/blockout.py`), used by every option.
- [ ] `wbc2-details.md` lists every visible part; the prompts say what to do with each.
- [ ] `concept/option-a`, `-b`, `-c`, each with `sheet.png`, `in-game.png` and a title that starts
      with its role, checked against the list, in review.
- [ ] `node hub/server/art-cli.js validate` reports no problems.
