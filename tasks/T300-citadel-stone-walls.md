---
id: T300
title: Citadel high detail model with real stone walls, true to the concept
status: review
implementer: claude
reviewer: claude
branch: claude/T300-citadel-stone-walls
depends_on: [T293]
area: [art]
scope: [art/models/dwarves/citadel/fortress/**, content/art/dwarves/citadel/**, PROGRESS.md, tasks/T300-citadel-stone-walls.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/body v003 (VA03) in the Hub and approve or leave a note
---

## Goal

Owner (2026-12-24, Hub button "new version of model/body", from v002): not
faithful to the concept, the walls are rather smooth, more detail; remember War
for Westeros and the reference.

## Acceptance checks

- [x] Every wall shows single stones from foot to top, also inside the yard.
- [x] Shapes match `views/body` v005 (large dome, forge, quarters, gate).
- [x] New version of `model/body` in the Hub, in review, with an honest verdict.
- [ ] The owner approves.

## Implementer report

- One Tripo run from `views/body` v005 (HD v3.5, detailed, 1.5M faces, 4K, task
  `01a2aabc-849a-7161-ba4b-cb4fd9b13d6b`): same smooth walls inside the yard, not added to the Hub.
  The credits charged were not checked.
- So the model is built in Blender, stone by stone: `model/body` v003 (VA03), 1.2 million triangles, 69 MB.
- `verify_high.py` passes: round walls have stone from foot to top, outline fits the four sides by 97 to 98 %.
- Added from the approved concept, not in the four sides: banners, embers, anvils, coal, crates, iron, cut stone.
- Known differences: joints a little deeper and tower feet a little wider than in the picture; no cart, crane or smoke.
- No independent reviewer ran.

Next, by the owner's button: mark `tripo` with `--author owner`, then the light model baked from v003.
