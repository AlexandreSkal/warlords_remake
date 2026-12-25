---
id: T365
title: Return animation of the Ore Mine, from empty ground through the ruin to the finished mine
status: review
implementer: claude
reviewer: claude
branch: claude/T365-ore-mine-return
depends_on: [T360]
area: [art]
scope: [content/art/common/ore-mine/**, art/models/common/ore-mine/**, tasks/T360-ore-mine-3d.md, tasks/T365-ore-mine-return.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Watch animation/construction (VA01) of the Ore Mine in the Hub and approve or leave a note
---

## Goal

Owner request from the Hub Flow (2026-12-25): `animation/construction` for `common/ore-mine`, from empty ground to the
finished mine through its stages, in the game camera, driven by one progress number, so it can stop at any moment and
run backwards. A mine comes back by itself: no builders, scaffolding or crane.

## Acceptance checks

- [x] `verify_coming_back.py` passes: empty ground at 0; at 0.30, 0.56 and 1 the approved ruin, half restored mine and
  light model; nothing pops up in sight; no jumps; the GLB moves as the film does.
- [x] The film ends on the approved light model, grey (neutral), then shows it converted.
- [x] A second film stops the work and runs it backwards.
- [ ] The owner approves; then mark `animation`.

## Implementer report

- Started from the Gold Mine (T359), not the Citadel: it is the same kind of return. Its engine is imported, not copied.
- 1,156 parts, 20,417 triangles in the mesh, 16,031 at most at once: above the 15,000 of a finished building, in the
  ruin, because moving pieces keep their hidden sides. The finished mine shows 12,038.
- Loose stones lie turned another way than in the approved ruin and half restored mine; fallen pieces differ by up to 8 mm.
- Pieces may pass through each other for a moment on their way; paths were checked by eye, not measured.
- The film is drawn by Eevee, the approved pictures by Cycles, so its light is a little flatter.
- Not in Unreal. Too many bones for a skeleton on each mine: as for the Gold Mine, turn the clip into a table of places
  read by the material. Dust and sound belong to that step.

## Review

Self-review by Claude on frames of both films; no independent reviewer ran.
