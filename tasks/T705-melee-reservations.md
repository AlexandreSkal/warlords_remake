---
id: T705
title: Reserve melee positions and compare with T701
status: in-progress
implementer: codex       # claude only in a session the owner opened
reviewer: codex
branch: codex/T705-melee-reservations
depends_on: [T701]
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

Keep attackers from competing for the same space and compare the same fight with T701.
