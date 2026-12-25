---
id: T398
title: Return animation of the Ore Mine, level 3
status: review
implementer: claude
reviewer: claude
branch: claude/T398-ore-mine-level-3-return
depends_on: [T365, T395]
area: [art]
scope: [content/art/common/ore-mine/**, art/models/common/ore-mine/**, tasks/T398-ore-mine-level-3-return.md, tasks/T395-ore-mine-level-3-3d.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at animation/level-3-construction (VA01) in the Hub; accept it or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-25): `animation/level-3-construction` for `common/ore-mine`, the return of the
mine of level 3 from its ruin to the finished mine, as at level 1, driven by one progress number. No builders.

## Acceptance checks

- [x] `verify_coming_back.py <work> <models> level-3` passes.
- [x] Level 1 moves exactly as before.
- [x] The film shows the approved ruin, half restored mine and finished mine; a second one stops and runs backwards.
- [x] In the Hub as review.
- [ ] The owner accepts it.

## Implementer report

- `coming_back_level.py` on the code of level 1; `verify_coming_back.py` passes for level 3, and again for level 1 with
  its approved GLB. Level 1 gives the same corners as before at 81 moments.
- 1,127 parts, 24,773 triangles in the mesh, 19,043 at most at once: above the 15,000 of a finished building, only while
  it comes back, because moving pieces keep their hidden sides.
- `make_mine.py pieces` left out pieces hidden in a stage once crumbs were dropped; now it keeps them.
- Loose stones lie turned another way than in the approved stages. Pieces may pass through each other for a moment on
  their way; checked by eye on stills and frames, not measured.
- The flames and the darker inside of the hoods are only in the film; the GLB has the shade of the light model.
- Not in Unreal.

## Review

Self-review by Claude; no independent reviewer ran.
