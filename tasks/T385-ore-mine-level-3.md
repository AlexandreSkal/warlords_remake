---
id: T385
title: Concept of the Ore Mine, level 3
status: review
implementer: claude
reviewer: claude
branch: claude/T385-ore-mine-level-3
depends_on: [T343, T372]
area: [art]
scope: [content/art/common/ore-mine/**, art/concepts/common/ore-mine/**, tasks/T385-ore-mine-level-3.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at level 3 of the Ore Mine in the Hub and approve it or ask for changes
---

## Goal

The owner pressed the Flow button (2026-12-25): the largest Ore Mine, `concept/level-3`, drawn from
the approved `concept/character` (VA02) and the WBC2 picture BRM2, told apart from above at once.

## Acceptance checks

- [x] `wbc2-details.md` lists the parts of level 3 and what is new against the level below.
- [x] `concept/level-3` has `sheet.png` and `in-game.png`, linked with `--from concept/character@v001`.
- [x] Side by side at one scale it is told apart from level 1, and from a draft of level 2.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] The owner approves it.

## Implementer report

- Rendered in Blender, as VA02 was. `build_level.py` runs the code of level 1 (`character.py`) and adds
  only what is new. Run it with `render_level.sh`; the four pictures render at once, about 3 minutes.
- Pyramid and hoist keep the size of level 1, as in WBC2. The mine measures 9.0 x 11.7 m, inside
  the 6 cells (12 m) of `mine.json`; the tongues of the carts reach 6.1 m from the middle.
- `concept/levels` compares levels 1 and 3. Level 2 has no concept yet: the owner asked for 3 only.
  `build_level.py -- 2` already makes a draft of it; it is not in the Hub.
- In a match level 3 now wears level 1 made larger (T381); its own model will have the real size.
- The fire is only for the picture: in the game it should be an effect, not part of the model.

## Review

Self-review by Claude, part by part against `wbc2-details.md`; no independent reviewer ran.
