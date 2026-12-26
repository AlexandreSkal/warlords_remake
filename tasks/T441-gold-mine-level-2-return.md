---
id: T441
title: Return animation of the Gold Mine, level 2
status: review
implementer: claude
reviewer: claude
branch: claude/T441-gold-mine-level-2-return
depends_on: [T359, T407, T430]
area: [art]
scope: [content/art/common/gold-mine/**, art/models/common/gold-mine/**, tasks/T441-gold-mine-level-2-return.md, tasks/T430-gold-mine-level-2-3d.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the return of the Gold Mine, level 2, in the Hub and approve it or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-26): `animation/level-2-construction` for `common/gold-mine`, the return of the
mine of level 2 (`BRG1`) from its ruin to the finished mine, as at level 1, driven by one progress number. No builders.

## Acceptance checks

- [ ] `verify_coming_back.py <work> <models> level-2` passes.
- [ ] Levels 1 and 3 move exactly as before.
- [ ] The film shows the approved ruin, half restored mine and finished mine; a second one stops and runs backwards.
- [ ] In the Hub as review.
- [ ] The owner accepts it.
