---
id: T396
title: Concept of the Crystal Mine, level 3
status: review
implementer: claude
reviewer: claude
branch: claude/T396-crystal-mine-level-3
depends_on: [T341, T372]
area: [art]
scope: [content/art/common/crystal-mine/**, art/concepts/common/crystal-mine/**, tasks/T396-crystal-mine-level-3.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at concept/level-3 (VA01) of the Crystal Mine in the Hub and approve it or ask for a change
---

## Goal

The owner pressed the Flow button (2026-12-25): the largest Crystal Mine, `concept/level-3`, drawn from
the approved `concept/character` (VA02) and the WBC2 picture BRC2, told apart from above at once.

## Acceptance checks

- [x] `wbc2-details.md` lists the parts of level 3 and what is new against the level below.
- [x] `concept/level-3` has `sheet.png` and `in-game.png`, linked with `--from concept/character@v001`.
- [x] Side by side at one scale it is told apart from level 1, and from a draft of level 2.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] The owner approves it.

## Implementer report

- Rendered in Blender, as VA02 was. `build_level.py` runs the code of level 1 (`character.py`) and adds
  only what is new; run it with `render_level.sh`.
- The stone, its foot, the rubble, the violet crystals and their cart are those of level 1, as in WBC2.
- `concept/levels` compares levels 1 and 3. Level 2 has no concept yet: the owner asked for 3 only.
  `render_level.sh 2` already makes a draft of it; it is not in the Hub.
- In a match level 3 now wears level 1 made larger (T383); its own model will have the real size.
- It measures 8.9 x 9.7 m with the tongues of the carts, inside the 6 cells (12 m) of `mine.json`.

## Review

Self-review by Claude, part by part against `wbc2-details.md`; no independent reviewer ran.
