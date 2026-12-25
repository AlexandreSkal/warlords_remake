---
id: T393
title: Concept of the Quarry, level 3
status: review
implementer: claude
reviewer: claude
branch: claude/T393-quarry-level-3
depends_on: [T344, T372]
area: [art]
scope: [content/art/common/quarry/**, art/concepts/common/quarry/**, tasks/T393-quarry-level-3.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at level 3 of the Quarry in the Hub and approve it or ask for changes
---

## Goal

The owner pressed the Flow button (2026-12-25): the largest Quarry, `concept/level-3`, drawn from
the approved `concept/character` (VA02) and the WBC2 picture BRS2, told apart from above at once.

## Acceptance checks

- [x] `wbc2-details.md` lists the parts of level 3 and what is new against the level below.
- [x] `concept/level-3` has `sheet.png` and `in-game.png`, linked with `--from concept/character@v001`.
- [x] Side by side at one scale it is told apart from level 1.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] The owner approves it.

## Implementer report

- Rendered in Blender, as VA02 was. `build_level.py` runs the code of level 1 (`character.py`) and
  changes only what level 3 changes. Run it with `render_level.sh`.
- Hill 5.0 m high (level 1: 3.2 m) on the same foot; ladders are laid against the rock by the script.
  With the tongues of the carts the mine stays inside the 6 cells (12 m) of `mine.json`.
- `concept/levels` compares levels 1 and 3. Level 2 has no concept: the owner asked for 3 only.
- In a match level 3 wears level 1 made larger until it has a model of its own.
- Nothing of level 1 changed.

## Review

Self-review by Claude, part by part against `wbc2-details.md`; no independent reviewer ran.
