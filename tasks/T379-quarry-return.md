---
id: T379
title: Return animation of the Quarry, from empty ground through the ruin to the finished quarry
status: review
implementer: claude
reviewer: claude
branch: claude/T379-quarry-return
depends_on: [T363]
area: [art]
scope: [content/art/common/quarry/**, art/models/common/quarry/**, tasks/T363-quarry-3d.md, tasks/T379-quarry-return.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Watch animation/construction VA01 of the Quarry in the Hub and approve or leave a note
---

## Goal

Owner request from the Hub Flow (2026-12-25): `animation/construction` for `common/quarry`, level 1, from empty ground to
the finished quarry through its stages, in the game camera, driven by one progress number, so it can stop at any moment
and run backwards. A mine comes back by itself: no builders, scaffolding or crane.

## Acceptance checks

- [x] `verify_coming_back.py` passes: empty ground at 0; at 0.30, 0.56 and 1 every corner of the approved ruin, half
  restored quarry and light model; nothing pops up in sight; no jumps; the GLB moves as the film does.
- [x] The film ends on the approved light model, grey (neutral), then shows it converted.
- [x] A second film stops the work and runs it backwards.
- [ ] The owner accepts it; then mark `animation`.

## Implementer report

- Started from the Ore Mine (T365), not the Citadel: it is the same kind of return. Its engine is imported; the script
  that draws was copied and changed, because the mines differ in material, meadow and camera.
- 615 parts. 27,005 triangles in the mesh, 24,876 at most at once and 17,572 at the end: above the 15,000 of a finished
  building, because the rock of two stages is there while one gives way to the other, and moving pieces keep hidden sides.
  In the game swap to the light model (12,078) once it is finished.
- Pieces may pass through each other for a moment on their way; paths were checked by eye, not measured.
- The film is drawn by Eevee, the approved pictures by Cycles, so its light is a little flatter.
- Not in Unreal. As for the other mines, turn the clip into a table of places read by the material. Dust and sound
  belong to that step.

## Review

Self-review by Claude on frames of both films; no independent reviewer ran.
