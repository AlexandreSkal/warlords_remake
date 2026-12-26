---
id: T432
title: Concept of the Quarry, level 2
status: review
implementer: claude
reviewer: claude
branch: claude/T432-quarry-level-2
depends_on: [T344, T372, T393]
area: [art]
scope: [content/art/common/quarry/**, art/concepts/common/quarry/**, tasks/T432-quarry-level-2.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the concept of the Quarry, level 2, in the Hub and approve it or ask for changes
---

## Goal

The owner pressed the Flow button (2026-12-26): the Quarry of level 2, `concept/level-2`, drawn from the
approved `concept/character` (VA02) and the WBC2 picture BRS1, told apart from above from levels 1 and 3.

## Acceptance checks

- [x] `wbc2-details.md` lists the parts of level 2 and what is new against level 1.
- [x] `concept/level-2` has `sheet.png` and `in-game.png`, linked with `--from concept/character@v001`.
- [x] Side by side at one scale it is told apart from levels 1 and 3 (`concept/levels`).
- [x] The script still makes the same level 3.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] The owner approves it.

## Implementer report

- Rendered in Blender from the code of the approved concept, as level 3 was: `build_level.py --level 2`,
  or `LEVEL=2 render_level.sh`. `JOBS=2` draws two pictures at a time when memory is short.
- Hill 3.9 m high; level 1 has 3.2 m, level 3 has 5.0 m. It takes 10.2 x 8.2 m of its place of 6 cells.
- Level 3 did not change: the script gives it the very same code and places as before (compared by hash).
  The model of level 3 was not rebuilt.
- An overlap check of the solid: carts, signs, ladders and kegs are clear of each other. Small stones
  touch some kegs, the ladder feet and one cart, and the right ladder rests in the rock.
- `concept/levels` v002 compares the three levels.
- The hidden hills of the ruin and the half restored stage are in the solid but were not looked at;
  `stages_level.py` still knows level 3 only. That is the next stage.

## Review

Self-review by Claude, part by part against `wbc2-details.md`; no independent reviewer ran.
