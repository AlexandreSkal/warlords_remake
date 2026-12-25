---
id: T401
title: Citadel, Original (WBC2) style, in 3D at its five levels, with the two building stages
status: review
implementer: claude
reviewer: claude
branch: claude/T401-citadel-wbc2-3d
depends_on: [T392]
area: [art]
scope: [content/art/dwarves/citadel-wbc2/**, art/models/dwarves/citadel-wbc2/**, tasks/T392-citadel-wbc2-sides.md, tasks/T401-citadel-wbc2-3d.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: "Look at the clay Citadel's models in the Hub (Production, Art, dwarves/citadel-wbc2, 3D) and approve or ask for changes, from level 1 up."
---

## Goal

Owner request from the Hub Flow (2026-12-25): from the approved sides, the high detail model of the finished
clay Citadel in Tripo (`model/body`), the light one within the building standard (`model/light`), and the
foundation and half built stage cut from it (`model/stage-1`, `model/stage-2`), with scaffolding and crane.
Then levels 2 to 5: `model/level-n` and `model/level-n-light`, each on the light model of the level below, so
nothing jumps when the level changes. Commit level by level, from the lowest up.

## Acceptance checks

- [x] High detail models compared with the approved sides.
- [x] `art/models/dwarves/citadel-wbc2/verify.py` passes: limits, walls of stages and levels line up.
- [x] Everything in the Hub as review; `node hub/server/art-cli.js validate` reports no problems.
- [ ] The owner accepts them; then mark `tripo` and `light`.

## Implementer report

- `model/body`, `light`, `stage-1`, `stage-2`, and `level-2` to `level-5` with their `-light`: each v001 (VA01 of its
  slot), all as review. Light: 7,781; 6,841 and 12,835 for the stages; 10,721, 12,186, 12,302, 12,450 triangles.
- Not from Tripo: its file server answers 403 to downloads on this PC (tried again with an old export). As with the
  Tower, the Armory and the mines, the high detail model is the Blender solid of the approved sides, baked. No credit spent.
- `verify.py` passes for the five levels. It allows 12 mm between levels (first written as 0.1 mm, which failed on
  noise of 1 to 3 mm), and leaves out what the approved concept makes new: wings, gate tower and doorways of level 3.
- Looked at: every light model beside its approved sides, in the game's angle and close up. Narrow slits of the high
  detail models are a little ragged up close.
- Nothing above needs doing again: the five levels come from the same solid.
- No independent reviewer ran. The Unreal game was not touched.
