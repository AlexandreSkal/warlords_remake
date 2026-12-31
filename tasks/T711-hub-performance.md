---
id: T711
title: Measure Hub performance
status: in-progress            # todo | in-progress | review | changes | blocked | done | retired
implementer: codex       # claude only in a session the owner opened
reviewer: codex
branch: codex/T711-hub-performance
depends_on: []
area: [hub]             # hub | simulation | gameplay | data | art | infra | docs
scope: [tasks/T711-hub-performance.md]  # globs this task may edit; used for the overlap check
validation: [manual]      # unit | e2e | manual
critics: [critic-architecture]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:             # owner, when the owner must act
owner_action:           # what the owner must do, one line
---

## Goal

Measure live Hub page timings, transfers and resource use. Identify bottlenecks without changing runtime code.
