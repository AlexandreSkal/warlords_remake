---
id: T161
title: Dwarf Runner final concept, T-pose, gear and views
status: review
implementer: claude
reviewer: claude
branch: claude/T161-dwarf-runner-views
depends_on: [T159]
area: [art]
scope: [content/art/dwarves/dwarf-runner/**, tasks/T161-dwarf-runner-views.md, tasks/T159-dwarf-style-and-runner-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on: owner
owner_action: Approve concept/character v002 in the Hub, then the body, the gear and the views.
---

## Goal

The owner approved option A of the Dwarf Runner (2026-12-23) and asked to go on
to the views. Make what the art flow needs up to step 4.

## Acceptance checks

- [x] `concept/character` v002, `concept/body`, `concept/satchel`,
      `concept/rope` and four views of each piece in the main Hub, in review.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner approves `concept/character` v002; then mark concept, gear, views.

## Implementer report

- Boots changed from laced to the plain ones of the Infantry (proposed with
  the options). Satchel and rope are separate pieces, like the Infantry gear.
- The generator puts a wormy crackle on cloth. What removed it: attach the
  approved sheet as the reference for materials. Asking only for "plain" cloth
  gave a cartoon look, and repainting the front turned the shirt navy; both
  were thrown away.
- Sides are mirrored, so left and right match exactly. All views are 2048 px
  with the same height.
- The back view is a little cleaner and redder than the front: even the
  colours at the bake.
- Steps 2 to 4 are not marked: they need the owner's approval of the concept.

## Review

Self-review by Claude; no independent reviewer ran.
