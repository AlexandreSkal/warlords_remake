---
id: T431
title: Concept of the Ore Mine, level 2
status: review
implementer: claude
reviewer: claude
branch: claude/T431-ore-mine-level-2
depends_on: [T343, T385]
area: [art]
scope: [content/art/common/ore-mine/**, art/concepts/common/ore-mine/**, tasks/T431-ore-mine-level-2.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the Ore Mine, level 2, in the Hub and approve it or ask for changes
---

## Goal

The owner pressed the Flow button (2026-12-26): the middle Ore Mine, `concept/level-2`, drawn from the
approved `concept/character` (VA02) and the WBC2 picture BRM1, told apart from levels 1 and 3 from above at once.

## Acceptance checks

- [x] `wbc2-details.md` lists the parts of level 2 and what is new against level 1.
- [x] `concept/level-2` has `sheet.png` and `in-game.png`, linked with `--from concept/character@v001`.
- [x] `concept/levels` shows the three levels at one scale, each told apart at once.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] The owner approves it.

## Implementer report

- Rendered in Blender like VA02 and level 3: `render_level.sh 2 <out> <Idle.glb>`. The draft of level 2 that T385 left in
  `build_level.py` had every part of BRM1 at the right proportions; only its comments changed, so level 3 is untouched.
- `concept/levels` v002 compares the three levels, with level 1 and 3 as they were approved.
- In the battle the left hood shows only its mouth and fire, as in WBC2.
- Next stage: `build_level.py` refuses stages of level 2 until `stages_level.py` can take it apart. The fire should be an effect in the game.

## Review

Self-review by Claude, part by part against `wbc2-details.md`; no independent reviewer ran.
