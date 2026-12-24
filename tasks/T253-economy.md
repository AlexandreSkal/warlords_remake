---
id: T253
title: Mines, workers and conversion in Unreal
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T253-economy
depends_on: [T252]
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/Economy/**, content/mechanics/**]
validation: [unit]
critics: [critic-gameplay, critic-architecture]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

The economy of a match.
Part of the first playable match, Dwarves against Dwarves (T248).

## Requirements

1. Mines by level pay their side, fuller with workers, until dry; then the
   residual rate. The stock limit holds.
2. Conversion by heroes, generals and the Citadel, as T248, 19 and the cards.
3. Razing: reward, loss of stock, ruin, return as neutral; a dry mine is gone.
4. A plain model for each mine: level, resource and owner can be told apart.

## Acceptance checks

- [ ] Automation tests written first, one behaviour at a time, all green.
- [ ] The cards of `content/mechanics-map/` say what is in Unreal.

## Implementer report

## Review
