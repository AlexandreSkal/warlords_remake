---
id: T254
title: Construction and production in Unreal
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T254-buildings
depends_on: [T252]
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/Buildings/**, content/mechanics/**]
validation: [unit]
critics: [critic-gameplay, critic-architecture]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Building, training and research.
Part of the first playable match, Dwarves against Dwarves (T248).

## Requirements

1. Placing on the grid with every reason for a refusal; paying; builders; repair.
2. Sites that grow, finished buildings, levels of the Citadel; what each unlocks.
3. Queues, training, researches, rally points, refunds, army limit.
4. The Citadel uses BP_Citadel; the others light stand-ins, one shape each.

## Acceptance checks

- [ ] Automation tests written first, one behaviour at a time, all green.
- [ ] The cards of `content/mechanics-map/` say what is in Unreal.

## Implementer report

## Review
