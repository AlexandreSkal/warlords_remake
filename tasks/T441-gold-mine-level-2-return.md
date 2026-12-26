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

- [x] `verify_coming_back.py <work> <models> level-2` passes.
- [x] Levels 1 and 3 move exactly as before.
- [x] The film shows the approved ruin, half restored mine and finished mine; a second one stops and runs backwards.
- [x] In the Hub as review.
- [ ] The owner accepts it.

## Implementer report

- `coming_back_level_2.py` on the class of level 3, whose own numbers are now attributes (`LATE`, `STACK`); `verify_coming_back.py`
  passes for level 2. Levels 1 and 3 give the same corners and shade as before at 31 moments; their models were not made again.
- 1,799 parts, 28,612 triangles in the mesh, 17,328 at most at once: above the 15,000 of a finished building, only while it
  comes back, because moving pieces keep their hidden sides.
- Pieces may pass through each other for a moment on their way; checked by eye on stills, not measured.
- The camera of the film is a little higher than in the approved picture, so that the wheels stay in it.
- The computer restarted while the films were drawn, with several sessions at work and its memory full. Damaged frames were found by opening each one,
  and drawn again.
- Nothing here touches level 3. Not in Unreal.

## Review

Self-review by Claude; no independent reviewer ran.
