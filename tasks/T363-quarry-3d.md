---
id: T363
title: Quarry in 3D, high detail, light and the two stages
status: review
implementer: claude
reviewer: claude
branch: claude/T363-quarry-3d
depends_on: [T358]
area: [art]
scope: [content/art/common/quarry/**, art/models/common/quarry/**, tasks/T358-quarry-views.md, tasks/T363-quarry-3d.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/body, model/light, model/stage-1 and model/stage-2 (all VA01) of the Quarry in the Hub and approve or leave a note
---

## Goal

Owner request from the Hub Flow (2026-12-25): from the approved sides, the high detail model of the
finished quarry in Tripo (`model/body`), the light one within the building standard (`model/light`), and
the ruin and the half restored quarry cut from the light one (`model/stage-1`, `model/stage-2`), without
builders, scaffolding or crane, with one clear spot for the colour of the owner.

## Acceptance checks

- [x] High detail model compared with the approved sides.
- [x] `art/models/common/quarry/verify.py` passes: limits, one picture set, pieces line up.
- [x] Stages look like the approved concepts of the stages.
- [x] Everything in the Hub as review.
- [ ] Owner accepts them; then mark `tripo` and `light`.

## Implementer report

- Change from the request: `model/body` is not from Tripo, and Tripo was not run (no credits spent). The solid behind the
  approved sides is used, as announced in T358 and done for the other mines: Tripo's site refuses downloads on this machine.
- Light 12,078, ruin 13,894, half restored 12,820 triangles (limit 15,000); two materials, one picture set of 4096 px.
- The rock that did not change keeps its points and picture in all stages; where the brow fell each stage has a patch.
- The owner's colour is the panel of the sign and the rim of the cart. Its worn spots are a darker shade of that colour,
  not bare wood as in the concept, because the game multiplies the picture by the colour.
- Known up close: edges of the rocks are more angular than in the high model; stones under 20 cm have eight faces.
- Not seen in Unreal. The three GLBs hold the same three pictures: import them once.

## Review

Self-review by Claude; no independent reviewer ran.
