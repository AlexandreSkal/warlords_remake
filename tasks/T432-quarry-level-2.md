---
id: T432
title: Concept of the Quarry, level 2
status: in_progress
implementer: claude
reviewer: claude
branch: claude/T432-quarry-level-2
depends_on: [T344, T372, T393]
area: [art]
scope: [content/art/common/quarry/**, art/concepts/common/quarry/**, tasks/T432-quarry-level-2.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

The owner pressed the Flow button (2026-12-26): the Quarry of level 2, `concept/level-2`, drawn from the
approved `concept/character` (VA02) and the WBC2 picture BRS1, told apart from above from levels 1 and 3.

## Acceptance checks

- [ ] `wbc2-details.md` lists the parts of level 2 and what is new against level 1.
- [ ] `concept/level-2` has `sheet.png` and `in-game.png`, linked with `--from concept/character@v001`.
- [ ] Side by side at one scale it is told apart from levels 1 and 3 (`concept/levels`).
- [ ] The script still makes the same level 3.
- [ ] `node hub/server/art-cli.js validate` reports no problems.
- [ ] The owner approves it.
