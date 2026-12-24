---
id: T181
title: Three Dwarven Smith options in the race style
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T181-dwarven-smith-options
depends_on: [T159]
area: [art]
scope: [content/art/dwarves/dwarven-smith/**, tasks/T181-dwarven-smith-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner request (2026-12-23): start the Dwarven Smith, the builder of the
Dwarves, with the usual flow: three concepts in the race style, the owner
approves one, then the next art steps.

## Acceptance checks

- [ ] Three clearly different options (`concept/option-a`, `-b`, `-c`), each
      `sheet.png` and `in-game.png`, in the main Hub, in review.
- [ ] Each one is told apart from the Infantry and the Runner from above.
- [ ] `node hub/server/art-cli.js validate` reports no problems.
