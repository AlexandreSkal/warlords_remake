---
id: T701
title: Improve melee spacing and film the battle
status: review
implementer: codex       # claude only in a session the owner opened
reviewer: codex
branch: codex/T701-melee-spacing
depends_on: []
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

Improve close combat movement and compare against the T698 battle.

## Implementation and verification

Combat.Turn failed on the instantaneous turn. Swing now turns up to 36 degrees
per rules step before contact without delaying the hit. Combat.Flank showed
an initial 1.43 cm lateral shift over 15 cm forward. With occupied approach
points checked against nearby radii the same unit shifted 6.39 cm over 13.57 cm.
Only short ground melee approaches to units use the alternate directions.
They are occupancy checks, not exclusive reservations.

RTSUnits.Spacing reproduced double correction against a solid defender.
Base.StepAside.Solid caught a subsequent squeeze through a narrow lane.
Limit recovery by depth and step speed, independently of the lateral push.
RTSUnits.Walk reproduced full stride speed on a truncated final step.

40 tests passed together in the worktree using two build actions:
Warlords.RTSUnits+Warlords.Game.Combat+Warlords.Game.Base.StepAside.
The original T698 steps and seed 1 ran to HUD DONE. Both local files in
~/Projects/warlords-media/shorts/03/ (Battle.mp4 and Compare.mp4) decoded
through all 331 frames at 20 fps. The melee still crowds in the centre.
Review pending. After merge rebuild and run Warlords.Game in primary.
