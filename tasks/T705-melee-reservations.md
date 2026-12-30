---
id: T705
title: Reserve melee positions and compare with T701
status: review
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

## Result

Built on T701 in this branch. Nearby melee attackers reserve contact areas
relative to moving enemies for 0.4 s at a time. They consider neighbours and
their claims, retain viable destinations and wait 0.25 s when the front is
full. A melee swing adds temporary clearance in the movement solver, capped
at 28 cm per fighter. Collision capsules, damage and attack range are unchanged.

## Verification

Combat.Room reproduced two attackers heading to the same side of a blocker.
Combat.Shoulder reproduced 8 cm of free space between allies already in range.
Both now pass, including the check for more than 20 cm with both still in reach.
42 tests passed together (Warlords.Game.Base.StepAside, Warlords.Game.Combat,
Warlords.RTSUnits). Unreal HUD DONE with the original T701 steps and seed 1.
Local output: ~/Projects/warlords-media/shorts/04/{Battle,Compare,Closeup}.mp4.
The full battle and comparison decode to 331 frames each. Closeup is at half
speed. The centre is wider but models still overlap in camera projection.
A full front can still make attackers wait. Review before merging to main.
