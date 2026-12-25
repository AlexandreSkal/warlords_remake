---
id: T359
title: Return animation of the Gold Mine, from empty ground through the ruin to the finished mine
status: review
implementer: claude
reviewer: claude
branch: claude/T359-gold-mine-return
depends_on: [T347]
area: [art]
scope: [content/art/common/gold-mine/**, art/models/common/gold-mine/**, tasks/T347-gold-mine-3d.md, tasks/T359-gold-mine-return.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Watch animation/construction (VC01) of the Gold Mine in the Hub and approve or leave a note
---

## Goal

Owner request from the Hub Flow (2026-12-25): `animation/construction` for `common/gold-mine`, from empty ground to
the finished mine through its stages, in the game camera, driven by one progress number, so it can stop at any moment
and run backwards. A mine comes back by itself: no builders, scaffolding or crane.

## Acceptance checks

- [x] `verify_coming_back.py` passes: empty ground at 0; at 0.30, 0.56 and 1 the approved ruin, half restored mine
  and light model, corner by corner; nothing pops up in sight; no jumps.
- [x] The film ends on the approved light model, grey (neutral), then shows it converted.
- [x] A second film stops the work and runs it backwards.
- [ ] The owner approves; then mark `animation`.

## Implementer report

- `coming_back.py` has the place and hours of 1,457 rigid parts; `make_coming_back.py` the shade, films and GLB.
- Only the 16 clods in the bucket differ from the approved ruin and half restored mine: they are those of the finished one.
- 24,904 triangles in the mesh of the return, 15,340 at most at once, just over the 15,000 of a finished building and
  only while the mine returns. Hidden faces are kept, because moving pieces show them.
- Pieces may pass through each other for a moment on their way; paths were checked by eye, not measured.
- The ground bursts only with clods. Dust and sound belong to the game step.
- Not in Unreal. A skeleton of 1,457 bones is too much for each mine: turn the clip into a table of places for each
  part (a texture), read by the material, as `M_CitadelSite` reads its hours from the vertices.

## Review

Self-review by Claude on frames of both films; no independent reviewer ran.
