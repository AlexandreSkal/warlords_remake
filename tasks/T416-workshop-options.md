---
id: T416
title: Three options of the Dwarf Workshop in the Original (WBC2) style
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T416-workshop-options
depends_on: [T233, T362, T369, T373]
area: [art]
scope: [content/art/dwarves/workshop/**, art/concepts/dwarves/workshop/**, tasks/T416-workshop-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Owner request from the Hub Flow (2026-12-25): three versions of the WBC2 Dwarf Workshop (BPWS) with
the fixed roles of T233, all in the building style `wbc2` (clay), so that it looks like one base
with the Armory, the Citadel and the Tower. Level 1 only: the Workshop has no other level.

## Acceptance checks

- [ ] Scale guide from plain blocks in the game camera (`scale/blockout.py`), used by every option.
- [ ] `wbc2-details.md` lists every visible part; the prompts say what to do with each.
- [ ] `concept/option-a`, `-b`, `-c`, each with `sheet.png`, `in-game.png` and a title that starts
      with its role, checked against the list, in review.
- [ ] `node hub/server/art-cli.js validate` reports no problems.
