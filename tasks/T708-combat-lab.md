---
id: T708
title: Build and film a combat lab and track quality in the Hub
status: review
implementer: codex       # claude only in a session the owner opened
reviewer: codex
branch: codex/T708-combat-lab
depends_on: [T706]
area: [gameplay, docs]             # hub | simulation | gameplay | data | art | infra | docs
scope: [unreal/**, content/playtests/**, AGENTS.md, PROGRESS.md]
validation: [unit, manual]      # unit | e2e | manual
critics: [critic-architecture]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:             # owner, when the owner must act
owner_action:           # what the owner must do, one line
---

## Goal

Film six reproducible combat scenarios, show movement diagnostics and publish a shared quality backlog in the Hub.

## Evidence and handoff

- Failed Lab and ContactTie first. Then 47 Unreal tests passed across Lab, Combat, Base.StepAside and RTSUnits. Python classification test passed.
- Six HUD DONE runs with paired 1600x900 videos and one synchronized crop. Playwright verified all 13 MP4 links in the live Hub. Independent profile-2 review passed through 0dd7df07.
- The playtest and chat instructions are live on main. Gameplay depends on T701, T705 and T706, still in review. After integration, rebuild and test Warlords.Game in the primary checkout.
- Inspect the 20 persistent flags in ranks before changing reservation or flank behavior. No claim of a general crowd fix.
