---
id: T382
title: Final concept and levels 2 to 5 of the Citadel, Original (WBC2) style
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T382-citadel-wbc2-levels
depends_on: [T369, T372, T373]
area: [art]
scope: [content/art/dwarves/citadel-wbc2/**, art/concepts/dwarves/citadel-wbc2/**, tasks/T382-citadel-wbc2-levels.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Owner request from the Hub Flow (2026-12-25): refine option A (VA01) into `concept/character` and
raise levels 2 to 5 (`concept/level-2` to `level-5`) from it on the same plot, in the style `wbc2`.

## Acceptance checks

- [ ] `wbc2-details.md` lists the parts of BKD1 to BKD4 and what is new at each level.
- [ ] `concept/character` keeps all 26 parts of VA01, its size and wall detail.
- [ ] `concept/level-2` to `level-5` have `sheet.png` and `in-game.png`, linked to `concept/character`.
- [ ] The five side by side at one scale: each is told apart from above at once.
- [ ] `node hub/server/art-cli.js validate` reports no problems.
- [ ] The owner approves them.
