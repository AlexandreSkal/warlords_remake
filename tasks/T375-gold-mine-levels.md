---
id: T375
title: Concepts of the Gold Mine, levels 2 and 3
status: review
implementer: claude
reviewer: claude
branch: claude/T375-gold-mine-levels
depends_on: [T331, T372]
area: [art]
scope: [content/art/common/gold-mine/**, art/concepts/common/gold-mine/**, tasks/T375-gold-mine-levels.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at levels 2 and 3 of the Gold Mine in the Hub and approve them or ask for changes
---

## Goal

The owner pressed the Flow button (2026-12-25): the larger mines, `concept/level-2` and
`concept/level-3`, drawn from the approved `concept/character` (VC02) and the WBC2 pictures
BRG1 and BRG2, told apart from above at once.

## Acceptance checks

- [x] `wbc2-details.md` lists the parts of both levels and what is new against the one below.
- [x] `concept/level-2` and `concept/level-3` have `sheet.png` and `in-game.png`, linked with
      `--from concept/character@v001`, and show every part of the list.
- [x] The three levels side by side at one scale: each is told apart at once.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] The owner approves both.

## Implementer report

- Codex was at its daily image limit (429, back on 2026-12-25 at about 19:05) and Antigravity is
  until 2026-12-31, so the pictures are rendered in Blender, as those of the other three mines.
  `build_level.py` runs the code of the approved level 1 (`build_mine.py`) for feet, winding gear,
  platform, trough, heap and carts, and adds the wider decks, braces and ladders. Run it with `render_level.sh`.
- Sizes are measured on the WBC2 pictures against the winding gear, the same at every level:
  drums at 7.2, 10.4 and 13.2 m. `scale/levels.py` has them as plain blocks.
- `concept/levels` puts the three side by side at one scale (`compare_levels.sh`).
- All battle pictures are 28 m wide, so units have one size; that of level 3 is square to hold the tower.
- Different from VC02: the look is that of a render, a little plainer. `draw_level.sh` and
  `level-prompt.txt` are ready to draw them with Codex, if the owner prefers that.
- Ground they cover: level 2 about 11.4 x 9.5 m, level 3 about 12.4 x 10.3 m; `mine.json` gives
  both 6 cells (12 m). Level 3 is a little over with the tip of its heap: look at it in Unreal.
- Level 1 is unchanged; nothing of it has to be redone.
- Next stages can come from the same solid: `build_level.py` renders the four sides already;
  ruin and half restored still have to be written for each level.

## Review

Self-review by Claude, part by part against `wbc2-details.md`; no independent reviewer ran.
