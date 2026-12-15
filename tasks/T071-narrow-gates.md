---
id: T071
title: Exercise diagonal and single-file crossings
status: done
implementer: codex       # set by the active profile
reviewer: codex
branch: codex/T071-narrow-gates
depends_on: []
area: [simulation, gameplay]
scope: [game/**, simulation/**, content/prototype/**]
validation: [manual]
critics: [critic-architecture, critic-gameplay, critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:             # owner, when the owner must act
owner_action:           # what the owner must do, one line
---

## Goal
Test opposing marches through diagonal and single-file gates using TDD.

## Implementer report
Both new 50-versus-50 cases stalled before the navigation changes. The regression checks arrival and collision clearance. Single-file traffic waits for the preceding formation to clear before releasing the opposite queue.

The blocked-destination test initially left the opposing formation waiting. Release the passage at the exit flank so destination congestion cannot hold the opposing queue.
## Review
Independent Codex review approved after the blocked-destination fix.
