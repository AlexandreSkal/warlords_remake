---
id: T409
title: Return animation of the Quarry, level 3
status: in_progress
implementer: claude
reviewer: claude
branch: claude/T409-quarry-level-3-return
depends_on: [T379, T405]
area: [art]
scope: [content/art/common/quarry/**, art/models/common/quarry/**, tasks/T409-quarry-level-3-return.md, tasks/T405-quarry-level-3-3d.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at animation/level-3-construction (VA01) in the Hub; accept it or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-25): `animation/level-3-construction` for `common/quarry`, the return of the
quarry of level 3 from its ruin to the finished one, as at level 1, driven by one progress number. No builders.

## Acceptance checks

- [x] `verify_coming_back.py <work> <models> level-3` passes.
- [x] Level 1 moves exactly as before.
- [ ] The film shows the approved ruin, half restored and finished quarry; a second one stops and runs backwards.
- [ ] In the Hub as review.
- [ ] The owner accepts it.

## Implementer report

- `coming_back_level.py` on the code of level 1: three carts, three ladders, three signs, six kegs.
- 737 parts, 28,657 triangles in the mesh, 26,441 at most at once: above the 15,000 of a finished building, only while it
  comes back, because rock of two stages is there and moving pieces keep their hidden sides.
- The body boxes of two carts share at most 2 % of their room, for a moment. Other pieces may pass through each other on
  their way; checked by eye, not measured.
- While the brow closes (about 0.78) small dark spots show between the rocks for a moment.
- The run stopped half way when its session ended; a second session finished it on the same branch.
- Not in Unreal.

## Review

Self-review by Claude; no independent reviewer ran.
