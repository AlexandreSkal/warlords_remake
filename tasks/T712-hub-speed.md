---
id: T712
title: Speed up the Hub and paginate owner tasks
status: in-progress            # todo | in-progress | review | changes | blocked | done | retired
implementer: codex       # claude only in a session the owner opened
reviewer: codex
branch: codex/T712-hub-speed
depends_on: []
area: [hub]             # hub | simulation | gameplay | data | art | infra | docs
scope: [hub/**]  # globs this task may edit; used for the overlap check
validation: [unit, e2e, manual]      # unit | e2e | manual
critics: [critic-architecture]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:             # owner, when the owner must act
owner_action:           # what the owner must do, one line
---

## Goal

Show five newest owner tasks with pagination and full Tasks link. Optimize maps, effects, art and mechanics. Repeat T711 measurements.
