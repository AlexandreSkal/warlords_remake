---
id: T706
title: Keep both melee ranks engaged
status: review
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

## Result

Built on T705. Near the enemy, body radii decide if a lane is usable.
Friendly claims still matter, but enemy destinations do not block advances.
A second rank can claim the far side and follow an outer arc. An autonomous
fighter treats a fully surrounded opponent as a fallback for two seconds
unless within reach. Explicit attacks still pursue the ordered opponent.

## Validation

Combat.Advance first stalled at X=-320 with sufficient width. Combat.RearRank
first stalled behind five allies for ten seconds. Combat.Surrounded first
ignored a second exposed opponent for eight seconds. All three passed in
the combined run of Warlords.Game.Combat, Warlords.Game.Base.StepAside and
Warlords.RTSUnits (45 passed). The original 55 guests, seed 1 and camera
ran to HUD DONE. Decoded Battle.mp4, Compare.mp4 (T705) and Compare-T701.mp4
in ~/Projects/warlords-media/shorts/05/ through all 331 frames. Sampled the
three fights side by side. The centre can still be dense. Review pending.
