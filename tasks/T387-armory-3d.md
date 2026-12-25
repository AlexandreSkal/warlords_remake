---
id: T387
title: Dwarf Armory in 3D, high detail, light and the two stages
status: review
implementer: claude
reviewer: claude
branch: claude/T387-armory-3d
depends_on: [T376]
area: [art]
scope: [content/art/dwarves/armory/**, art/models/dwarves/armory/**, tasks/T376-armory-views.md, tasks/T387-armory-3d.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the four models of the Armory in the Hub; accept them or comment.
---

## Goal

Owner request from the Hub Flow (2026-12-25): from the approved sides, the high detail model of the
finished Armory in Tripo (`model/body`), the light one within the building standard (`model/light`), and
the foundation and the half built Armory cut from the light one (`model/stage-1`, `model/stage-2`), so the
walls line up, with the scaffolding and the crane. Style Original (WBC2).

## Acceptance checks

- [x] High detail model compared with the approved sides.
- [x] `art/models/dwarves/armory/verify.py` passes: limits, one picture set, walls of the stages line up.
- [x] Stages look like the approved concepts.
- [x] Everything in the Hub as review; `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts them; then mark `tripo` and `light`.

## Implementer report

- Change from the request: `model/body` is not from Tripo. An old export was downloaded again as a test: its file server
  still answers 403 (Cloudflare), as in T347, T357 and T361. Not worked around; nothing generated, no credits spent. The
  solid behind the approved sides is used, as T376 foresaw.
- Light 10,480, foundation 4,987, half built 12,769 triangles (limit 15,000); two materials, one picture set of 4096 px.
- `verify.py` passes; the walls of the stages lie on the finished ones and show the same place of the picture.
- `compose.py` measures against the approved sides: outline 99.5 to 99.9% the same, colour within 4%.
- Known: slight corners on skulls and pillar feet up close; the door frame is blue on the picture, the game has to dye it.
- Not seen in Unreal. The three light GLB files hold the same pictures (about 13 MB each): import them once.

## Review

Self-review by Claude, looking at every picture; no independent reviewer ran.
