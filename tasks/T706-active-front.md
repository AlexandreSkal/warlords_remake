---
id: T706
title: Keep both melee ranks engaged
status: in-progress
implementer: codex       # claude only in a session the owner opened
reviewer: codex
branch: codex/T706-active-front
depends_on: [T705]
area: [gameplay]             # hub | simulation | gameplay | data | art | infra | docs
scope: [unreal/WarlordsSpike/Source/**]  # globs this task may edit; used for the overlap check
validation: [unit, manual]      # unit | e2e | manual
critics: [critic-architecture]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:             # owner, when the owner must act
owner_action:           # what the owner must do, one line
---

## Goal

Prevent stalled approaches, let the rear rank flank or find a reachable enemy, and film a comparison.
