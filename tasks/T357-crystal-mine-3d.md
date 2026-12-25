---
id: T357
title: Crystal Mine in 3D, high detail, light and the two stages
status: review
implementer: claude
reviewer: claude
branch: claude/T357-crystal-mine-3d
depends_on: [T346]
area: [art]
scope: [content/art/common/crystal-mine/**, art/models/common/**, art/pipeline/README.md, tasks/T346-crystal-mine-views.md, tasks/T357-crystal-mine-3d.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/body, model/light, model/stage-1 and model/stage-2 (all VA01) of the Crystal Mine in the Hub and approve or leave a note
---

## Goal

Owner request from the Hub Flow (2026-12-25): from the approved sides, the high detail model of the
finished mine in Tripo (`model/body`), the light one within the building standard (`model/light`), and
the ruin and the half restored mine cut from the light one (`model/stage-1`, `model/stage-2`), without
builders, scaffolding or crane, with one clear spot for the colour of the owner.

## Acceptance checks

- [x] High detail model compared with the approved sides.
- [x] `art/models/common/crystal-mine/verify.py` passes: limits, one picture set, pieces line up.
- [x] Stages look like the approved concepts of the stages.
- [x] Everything in the Hub as review.
- [ ] Owner accepts them; then mark `tripo` and `light`.

## Implementer report

- Change from the request: `model/body` is not from Tripo. Its site still answers 403 to every download on this machine;
  the way its guide gives (same link once over HTTP/2) was tried with the Gold Mine model of T347 and failed too.
  So Tripo was not run for this mine and no credits were spent. The solid behind the approved sides is used, as in T311 and T347.
- Light 11,458, ruin 11,743, half restored 11,011 triangles (limit 15,000); two materials, one picture set of 4096 px.
- `art/models/common/light_set.py` is shared: the Quarry and the Ore Mine have the same kind of solid and can use it.
- The owner's colour is the sign on the stone and the rim of the cart. The sign has a clean outline; the small worn
  spots of the concept are gone from it.
- Known up close: a faint line where the finished stone will break; small stones have eight faces.
- Not seen in Unreal. The three GLBs hold the same three pictures (10 MB each): import them once.

## Review

Self-review by Claude; no independent reviewer ran.
