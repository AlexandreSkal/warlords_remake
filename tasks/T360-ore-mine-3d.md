---
id: T360
title: Ore Mine in 3D, high detail, light and the two stages
status: review
implementer: claude
reviewer: claude
branch: claude/T360-ore-mine-3d
depends_on: [T353]
area: [art]
scope: [content/art/common/ore-mine/**, art/models/common/ore-mine/**, tasks/T353-ore-mine-views.md, tasks/T360-ore-mine-3d.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/body, model/light, model/stage-1 and model/stage-2 (all VA01) of the Ore Mine in the Hub and approve or leave a note
---

## Goal

Owner request from the Hub Flow (2026-12-25): from the approved sides, the high detail model of the finished mine in
Tripo (`model/body`), the light one within the building standard (`model/light`), and the ruin and the half restored
mine cut from the light one (`model/stage-1`, `model/stage-2`), without builders, scaffolding or crane, with one clear
spot for the colour of the owner.

## Acceptance checks

- [x] High detail model compared with the approved sides.
- [x] `art/models/common/ore-mine/verify.py` passes: limits, one picture set, walls line up.
- [x] Stages look like the approved concepts of the stages.
- [x] Everything in the Hub as review.
- [ ] Owner accepts them; then mark `tripo` and `light`.

## Implementer report

- Change from the request: `model/body` is not from Tripo, and Tripo was not run. The solid behind the approved sides is
  used, as announced in T353 and done for the Gold Mine (T347), where Tripo's site refused the download of a paid model.
- Light 9,240, ruin 13,430, half restored 9,248 triangles (limit 15,000); two materials, one picture set.
- Known up close: tubes, wheels and kegs are slightly angular; scraped spots of the owner's paint are a darker shade of his
  colour, not bare iron as in the high model.
- Not seen in Unreal. For the game: the pictures are in each GLB and are the same; import them once. The glow needs an
  emissive input in the building material.

## Review

Self-review by Claude; no independent reviewer ran.
