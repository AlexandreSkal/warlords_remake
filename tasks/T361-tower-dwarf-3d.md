---
id: T361
title: Dwarf Tower in 3D, high detail, light and the two stages
status: review
implementer: claude
reviewer: claude
branch: claude/T361-tower-dwarf-3d
depends_on: [T354]
area: [art]
scope: [content/art/dwarves/tower-dwarf/**, art/models/dwarves/tower-dwarf/**, tasks/T354-tower-dwarf-views.md, tasks/T361-tower-dwarf-3d.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/body, model/light, model/stage-1 and model/stage-2 of the Dwarf Tower in the Hub and approve or leave a note
---

## Goal

Owner request from the Hub Flow (2026-12-25): from the approved sides, the high detail model of the
finished tower in Tripo (`model/body`), the light one within the building standard (`model/light`), and
the foundation and the half built tower cut from the light one (`model/stage-1`, `model/stage-2`), so the
walls line up, with the scaffolding and the crane.

## Acceptance checks

- [x] High detail model compared with the approved sides.
- [x] `art/models/dwarves/tower-dwarf/verify.py` passes: limits, one picture set, walls of the stages line up.
- [x] Stages look like the approved concepts.
- [x] Everything in the Hub as review.
- [ ] Owner accepts them; then mark `tripo` and `light`.

## Implementer report

- Change from the request: `model/body` is not from Tripo. Tripo ran once from the four approved sides (HD v3.5, 4K,
  task 01a2ad5c-fd63-7e1c-8e34-786c1c8e97f6, model 01a2ad5e-59ba-7e4f-bd93-870303a88999) and the FBX export succeeded,
  but Cloudflare in front of its file server answers 403 "you have been blocked", as in T347 and T352. Not worked around.
  The solid behind the approved sides is used instead, as T354 foresaw. Credits were spent; do not generate it again.
- Light 9,058, foundation 4,555, half built 12,156 triangles (limit 15,000); two materials, one picture set of 4096 px.
- `verify.py` passes. It found the cut walls reading the wrong place of the picture; corrected.
- The clay was about 40% lighter than in the approved sides; corrected by a measured factor (`CLAY`).
- Known: slight corners on the dome up close; the bands are blue on the picture, the game has to dye them.
- Not seen in Unreal. The three GLB files hold the same pictures (about 12 MB each): import them once.

## Review

Self-review by Claude; no independent reviewer ran.
