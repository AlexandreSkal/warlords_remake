---
id: T440
title: Concept of the Crystal Mine, level 2
status: review
implementer: claude
reviewer: claude
branch: claude/T440-crystal-mine-level-2
depends_on: [T341, T372, T396]
area: [art]
scope: [content/art/common/crystal-mine/**, art/concepts/common/crystal-mine/**, tasks/T440-crystal-mine-level-2.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the concept of the Crystal Mine, level 2, in the Hub and approve it or ask for changes
---

## Goal

The owner pressed the Flow button (2026-12-26): the middle Crystal Mine, `concept/level-2`, drawn from the
approved `concept/character` (VA02) and the WBC2 picture BRC1, told apart from levels 1 and 3 from above at once.

## Acceptance checks

- [x] `wbc2-details.md` lists the parts of level 2 and what is new against level 1.
- [x] `concept/level-2` has `sheet.png` and `in-game.png`, linked with `--from concept/character@v001`.
- [x] `concept/levels` shows the three levels at one scale, each told apart at once.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] The owner approves it.

## Implementer report

- Rendered in Blender like VA02 and level 3: `render_level.sh 2 <work folder> <checkout with SourceArt> <warlords-media>`.
  The draft of level 2 that T396 left in `build_level.py` had every part of BRC1; only its comments changed, so
  level 3 is untouched and needs no new version.
- `concept/levels` v002 compares the three levels, with levels 1 and 3 as they were approved.
- Next stage: `stages_level.py` takes only level 3 apart; it must learn level 2 for the ruin and the half restored mine.

## Review

Self-review by Claude, part by part against `wbc2-details.md`; no independent reviewer ran.
