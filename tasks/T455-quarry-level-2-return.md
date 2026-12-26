---
id: T455
title: Return animation of the Quarry, level 2
status: review
implementer: claude
reviewer: claude
branch: claude/T455-quarry-level-2-return
depends_on: [T409, T448]
area: [art]
scope: [content/art/common/quarry/**, art/models/common/quarry/**, tasks/T455-quarry-level-2-return.md, tasks/T448-quarry-level-2-3d.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Watch the return of the Quarry, level 2, in the Hub and approve it or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-26): `animation/level-2-construction` for `common/quarry`, the return of the
quarry of level 2 (`BRS1`) from its ruin to the finished one, as at level 1, driven by one progress number. No builders.

## Acceptance checks

- [x] `verify_coming_back.py <work> <models> level-2` passes.
- [x] Levels 1 and 3 move exactly as before.
- [x] The film shows the approved ruin, half restored and finished quarry; a second one stops and runs backwards.
- [x] In the Hub as review.
- [ ] The owner accepts it.

## Implementer report

- `coming_back_level_2.py`, hours only, on the class of level 3, whose own hours are now attributes. Levels 1 and 3 give the
  same corners as before at 81 moments; their models and films were not made again.
- 670 parts, 27,497 triangles in the mesh, 25,309 at most at once: above the 15,000 of a finished building, only while it
  comes back, because rock of two stages is there and moving pieces keep their hidden sides.
- `make_coming_back.py glb` now has a key where each way begins and ends. Without it a small stone in flight was 7 cm off
  its place in the film and the check failed; now 6 mm at most. The models of levels 1 and 3 passed with the old keys.
- The body boxes of the two carts share at most 0.3 % of their room, for a moment. Other pieces may pass through each other
  on their way; checked by eye on stills, not measured.
- Nothing here touches level 3. Not in Unreal.

## Review

Self-review by Claude; no independent reviewer ran.
