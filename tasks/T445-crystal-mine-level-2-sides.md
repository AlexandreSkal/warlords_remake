---
id: T445
title: Sides and stages of the Crystal Mine, level 2
status: review
implementer: claude
reviewer: claude
branch: claude/T445-crystal-mine-level-2-sides
depends_on: [T440, T400]
area: [art]
scope: [content/art/common/crystal-mine/**, art/concepts/common/crystal-mine/**, art/models/common/crystal-mine/README.md, tasks/T440-crystal-mine-level-2.md, tasks/T445-crystal-mine-level-2-sides.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the sides, the ruin and the half restored stage of the Crystal Mine, level 2, in the Hub and approve them or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-26): from the approved `concept/level-2` (VA01 of its slot), the
four sides of the finished level at the scale of `views/body`, then its ruin and its half restored stage,
each with `sheet.png`, `in-game.png` and four sides.

## Acceptance checks

- [ ] `views/level-2`, `views/level-2-stage-1`, `views/level-2-stage-2`: front, left, back, right, with the
      pixels per metre and the ground line of `views/body`.
- [ ] `concept/level-2-stage-1`, `concept/level-2-stage-2`: `sheet.png` and `in-game.png`.
- [ ] `check_views.py <work> 12`: opposite sides mirror each other, one ground line, foot and rubble never move.
- [ ] No builders, scaffolding, crane, emblem or people of the mine; the owner's colour is grey in the stages.
- [x] The stages of level 3 keep their sizes to the centimetre (`SIZE` lines, before and after).
- [ ] `node hub/server/art-cli.js validate` reports no problems.
- [ ] The owner approves them.
