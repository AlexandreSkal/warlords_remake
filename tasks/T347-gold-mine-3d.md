---
id: T347
title: Gold Mine in 3D, high detail, light and the two stages
status: review
implementer: claude
reviewer: claude
branch: claude/T347-gold-mine-3d
depends_on: [T342]
area: [art]
scope: [content/art/common/gold-mine/**, art/models/common/**, art/pipeline/README.md, tasks/T342-gold-mine-views.md, tasks/T347-gold-mine-3d.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/body, model/light, model/stage-1 and model/stage-2 (all VC01) of the Gold Mine in the Hub and approve or leave a note
---

## Goal

Owner request from the Hub Flow (2026-12-25): from the approved sides, the high detail model of the
finished mine in Tripo (`model/body`), the light one within the building standard (`model/light`), and
the ruin and the half restored mine cut from the light one (`model/stage-1`, `model/stage-2`), without
builders, scaffolding or crane, with one clear spot for the colour of the owner.

## Acceptance checks

- [x] High detail model compared with the approved sides.
- [x] `art/models/common/gold-mine/verify.py` passes: limits, one picture set, feet and pieces line up.
- [x] Stages look like the approved concepts of the stages.
- [x] Everything in the Hub as review.
- [ ] Owner accepts them; then mark `tripo` and `light`.

## Implementer report

- Change from the request: `model/body` is not from Tripo. Tripo ran once from the four sides (HD v3.5, 4K, task
  01a2ad17-9620-798f-aad6-d14cd660e8e6, about 45 to 60 credits by the reference table) and finished, but the site
  answered 403 to every download, the preview too. No other way round was tried. The model is in the owner's Tripo
  Studio; nobody has looked at it. The solid behind the approved sides is used instead, the rule of T311 for open frames.
- Light 12,451, ruin 11,170, half restored 10,904 triangles (limit 15,000); two materials, one picture set of 4096 px.
- `art/models/common/light_solid.py` makes the light twins of any building written with `solid.py`: the other mines can use it.
- `verify.py` found the stages up to 2 cm off the finished mine (other random numbers); they now use its points.
- Known up close: wheels and barrels are slightly angular; the heap is smoother than in the high model.
- Not seen in Unreal. For the game: the pictures are 10 MB in each GLB and are the same three; import them once.
- An unfinished draft of the Ore Mine session (`character.py`, `stages.py`) lay in this worktree. Its final version is
  on main (T353); the draft is kept in `~/.cache/warlords-T347/ore-mine-draft-found-here/`.

## Review

Self-review by Claude; no independent reviewer ran.
