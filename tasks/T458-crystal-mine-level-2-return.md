---
id: T458
title: Return animation of the Crystal Mine, level 2
status: in_progress
implementer: claude
reviewer: claude
branch: claude/T458-crystal-mine-level-2-return
depends_on: [T374, T408, T453]
area: [art]
scope: [content/art/common/crystal-mine/**, art/models/common/crystal-mine/**, tasks/T458-crystal-mine-level-2-return.md, tasks/T453-crystal-mine-level-2-3d.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Owner request from the Hub Flow (2026-12-26): `animation/level-2-construction` for `common/crystal-mine`, the return of the
mine of level 2 (`BRC1`) from its ruin to the finished mine, as at level 1, driven by one progress number. No builders.

## Acceptance checks

- [x] `verify_coming_back.py <work> <models> level-2` passes.
- [x] Levels 1 and 3 move exactly as before.
- [ ] The film shows the approved ruin, half restored mine and finished mine; a second one stops and runs backwards.
- [ ] In the Hub as review.
- [ ] The owner accepts it.

## Implementer report

## Review
