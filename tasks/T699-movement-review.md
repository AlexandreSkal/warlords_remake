---
id: T699
title: Review battlefield movement
status: done
implementer: codex       # claude only in a session the owner opened
reviewer: codex
branch: codex/T699-movement-review
depends_on: []
area: [art]             # hub | simulation | gameplay | data | art | infra | docs
scope: [tasks/T699-movement-review.md]  # globs this task may edit; used for the overlap check
validation: [manual]      # unit | e2e | manual
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:             # owner, when the owner must act
owner_action:           # what the owner must do, one line
---

## Goal

Identify visible movement defects and propose fixes without changing gameplay.

## Findings

Reviewed the central fight in shorts/02/Unreal-Battle.mp4 at 20 fps,
including samples every 0.2 s from 1 to 2.6 s. The melee front compresses
while the ranged ranks hold. The original steps spawn 55 guests already
close together, with no approach order. This cannot isolate pathfinding
or prove collision penetration from the projected silhouettes.

Compare the same encounter with separated starts and an ordered approach.
Record body radius, intended and actual velocity, yaw, attack state, target
and blocked retries. Check contacts before changing separation strength.
WarUnit::WalkTo aims at the near edge. WarCombat::Fight retries blocked
approaches. Test distinct contact positions if attackers compete for space.
WarCombat::Begin halts and faces instantly, unlike rate-limited walking.
Check turn discontinuities and planted feet before tuning presentation.
No game code changed.
