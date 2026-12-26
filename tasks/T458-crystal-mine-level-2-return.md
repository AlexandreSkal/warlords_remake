---
id: T458
title: Return animation of the Crystal Mine, level 2
status: review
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
waiting_on: owner
owner_action: Watch the return of the Crystal Mine, level 2, in the Hub and approve it or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-26): `animation/level-2-construction` for `common/crystal-mine`, the return of the
mine of level 2 (`BRC1`) from its ruin to the finished mine, as at level 1, driven by one progress number. No builders.

## Acceptance checks

- [x] `verify_coming_back.py <work> <models> level-2` passes.
- [x] Levels 1 and 3 move exactly as before.
- [x] The film shows the approved ruin, half restored mine and finished mine; a second one stops and runs backwards.
- [x] In the Hub as review.
- [ ] The owner accepts it.

## Implementer report

- `coming_back_level_2.py` is the class of level 3 with two colours instead of three; hours unchanged. `verify_coming_back.py`
  passes for level 2, also for the GLB. Levels 1 and 3 give the same corners as before at 41 moments; not made again.
- 1,170 parts, 24,769 triangles in the mesh, 22,635 at most at once: above the 15,000 of a finished building, only while it
  comes back, because moving pieces keep their hidden sides.
- `touch` lists big pieces that cross for a moment on their way: pieces of the stone, boards and wheels, as at level 3.
- The white spot on a cut orange stump (T453) is gone from the film: the normals of the cuts are turned, as at level 1.
- Nothing here touches level 3. Not in Unreal.

## Review

Self-review by Claude on stills and frames of both films; no independent reviewer ran.
