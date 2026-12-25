---
id: T408
title: Return animation of the Crystal Mine, level 3
status: review
implementer: claude
reviewer: claude
branch: claude/T408-crystal-mine-level-3-return
depends_on: [T374, T406]
area: [art]
scope: [content/art/common/crystal-mine/**, art/models/common/crystal-mine/**, tasks/T408-crystal-mine-level-3-return.md, tasks/T406-crystal-mine-level-3-3d.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at animation/level-3-construction (VA01) in the Hub; accept it or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-25): `animation/level-3-construction` for `common/crystal-mine`, the return of
the mine of level 3 from its ruin to the finished mine, as at level 1, driven by one progress number. No builders.

## Acceptance checks

- [x] `verify_coming_back.py <work> <models> level-3` passes.
- [x] Level 1 moves exactly as before.
- [x] The film shows the approved ruin, half restored mine and finished mine; a second one stops and runs backwards.
- [x] In the Hub as review.
- [ ] The owner accepts it.

## Implementer report

- A first session stopped when the PC ran out of memory; a second one went on from its worktree.
- `verify_coming_back.py` passes for level 3. Level 1 gives the same corners as before at 81 moments.
- 1,482 parts, 25,741 triangles in the mesh, 23,117 at most at once: above the 15,000 of a finished building, only while it
  comes back, because moving pieces keep their hidden sides.
- `touch` lists big pieces that cross for a moment on their way: pieces of the stone, boards and wheels of the carts.
- Not in Unreal.

## Review

Self-review by Claude on stills and frames of both films; no independent reviewer ran.
