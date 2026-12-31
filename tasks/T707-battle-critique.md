---
id: T707
title: Assess combat readability against modern RTS games
status: done
implementer: codex       # claude only in a session the owner opened
reviewer: codex
branch: codex/T707-battle-critique
depends_on: []
area: [gameplay]             # hub | simulation | gameplay | data | art | infra | docs
scope: [tasks/T707-battle-critique.md]
validation: [manual]
critics: [critic-architecture]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:             # owner, when the owner must act
owner_action:           # what the owner must do, one line
---

## Goal

Review the T706 footage and identify the most important remaining issues.

## Assessment

Sampled the full 16.55 s T706 film and examined seconds 5–10 more closely.
The groups close early. Ranged troops can stand and shoot, but the melee is
hard to read as living silhouettes merge with fallen bodies and shadows.
The fixed close start cannot demonstrate approach tactics or establish
pathfinding failures. Prioritize team contrast, hit feedback and a wider
approach test with visible orders and per-unit activity before more tuning.
Compared visual legibility with Age of Mythology: Retold screenshots and
Age of Empires IV developer notes on team colors and weapon silhouettes.
