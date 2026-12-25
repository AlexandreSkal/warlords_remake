---
id: T374
title: Return animation of the Crystal Mine, from empty ground through the ruin to the finished mine
status: review
implementer: claude
reviewer: claude
branch: claude/T374-crystal-mine-return
depends_on: [T357]
area: [art]
scope: [content/art/common/crystal-mine/**, art/models/common/crystal-mine/**, tasks/T357-crystal-mine-3d.md, tasks/T374-crystal-mine-return.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve or refuse the return of the Crystal Mine (animation/construction VA01) in the Hub.
---

## Goal

Owner request from the Hub Flow (2026-12-25): `animation/construction` for `common/crystal-mine`, from empty ground to
the finished mine through its stages, in the game camera, driven by one progress number, so it can stop at any moment
and run backwards. A mine comes back by itself: no builders, scaffolding or crane. Level 1 only.

## Acceptance checks

- [x] `verify_coming_back.py` passes: empty ground at 0; at 0.30, 0.56 and 1 the approved ruin, half restored mine and
  light model; nothing pops up in sight; no jumps; the GLB moves as the film does.
- [x] The film ends on the approved light model, grey (neutral), then shows it converted.
- [x] A second film stops the work and runs it backwards.
- [ ] The owner approved VA01.

## Implementer report

- Started from the Gold Mine and the Ore Mine (T359, T365), not the Citadel: it is the same kind of return.
- 809 parts, 21,397 triangles in the mesh, 19,907 at most at once: above the 15,000 of a finished building, because
  moving pieces keep their hidden sides.
- `touch` lists the big pieces that cross on their way. Boards of the cart and its wheels do for a moment; the pieces of
  the stone only touch what they lie on when they leave or arrive.
- The film is drawn by Eevee, the approved pictures by Cycles, so its light is a little flatter.
- Not in Unreal. Too many bones for a skeleton on each mine: as for the Gold Mine, turn the clip into a table of places
  read by the material. Dust and sound belong to that step.

## Review

Self-review by Claude on frames of both films; no independent reviewer ran.
