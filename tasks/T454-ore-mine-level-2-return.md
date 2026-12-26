---
id: T454
title: Return animation of the Ore Mine, level 2
status: review
implementer: claude
reviewer: claude
branch: claude/T454-ore-mine-level-2-return
depends_on: [T365, T398, T446]
area: [art]
scope: [content/art/common/ore-mine/**, art/models/common/ore-mine/**, tasks/T454-ore-mine-level-2-return.md, tasks/T446-ore-mine-level-2-3d.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Watch the return of the Ore Mine, level 2, in the Hub and approve it or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-26): `animation/level-2-construction` for `common/ore-mine`, the return of the
mine of level 2 (`BRM1`) from its ruin to the finished mine, as at level 1, driven by one progress number. No builders.

## Acceptance checks

- [x] `verify_coming_back.py <work> <models> level-2` passes.
- [x] Levels 1 and 3 move exactly as before.
- [x] The film shows the approved ruin, half restored mine and finished mine; a second one stops and runs backwards.
- [x] In the Hub as review.
- [ ] The owner accepted it.

## Implementer report

- `coming_back_level_2.py` on the class of level 3, whose own numbers are now attributes (`HOOD`, `CARTS`, `KEEPS`, `FILLED`, `FIRES`).
  Levels 1 and 3 give the same corners as before at 81 moments; their models were not made again.
- 1,164 parts, 23,213 triangles in the mesh, 17,530 at most at once: above the 15,000 of a finished building, only while
  it comes back, because moving pieces keep their hidden sides.
- The first run of `make_mine.py pieces` laid one brick of the ruin 13 mm from the approved model (limit 12); three more
  runs gave one and the same result, with all bricks within the limit, and that one is used.
- The pictures are those inside the approved light GLB (JPEG); no new bake.
- Loose stones lie turned another way than in the approved stages. Pieces may pass through each other for a moment on
  their way; checked by eye on stills and frames, not measured.
- The flames and the darker inside of the hoods are only in the film; the GLB has the shade of the light model.
- Nothing here touches level 3. Not in Unreal.

## Review

Self-review by Claude; no independent reviewer ran.
