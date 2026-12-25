---
id: T407
title: Return animation of the Gold Mine, level 3
status: in_progress
implementer: claude
reviewer: claude
branch: claude/T407-gold-mine-level-3-return
depends_on: [T359, T397]
area: [art]
scope: [content/art/common/gold-mine/**, art/models/common/gold-mine/**, tasks/T407-gold-mine-level-3-return.md, tasks/T397-gold-mine-level-3-3d.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at animation/level-3-construction in the Hub; accept it or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-25): `animation/level-3-construction` for `common/gold-mine`, the return of the
mine of level 3 from its ruin to the finished mine, as at level 1, driven by one progress number. No builders.

## Acceptance checks

- [x] `verify_coming_back.py <work> <models> level-3` passes.
- [x] Level 1 moves exactly as before.
- [ ] The film shows the approved ruin, half restored mine and finished mine; a second one stops and runs backwards.
- [ ] In the Hub as review.
- [ ] The owner accepts it.
