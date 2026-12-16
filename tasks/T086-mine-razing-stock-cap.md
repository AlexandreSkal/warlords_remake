---
id: T086
title: Mine razing and the stock cap
status: todo
implementer: codex
reviewer: codex
branch: codex/T086-mine-razing
depends_on: [T082]
area: [simulation, gameplay]
scope: [game/**, simulation/**, bridge/**]
validation: [unit, manual]
critics: [critic-architecture, critic-gameplay, critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on: owner
owner_action: Specify the one-time razing payout and its recipient. The manual gives no amount.
---

## Goal

Mines can be attacked and razed for a one-time boost, and each resource has a cap.

## Context

Left out of T082. From the WBC2 manual: cap of 500 plus 500 per Keep level; a razed
mine gives a one-time boost and kills the Peasants inside. Mine hits by level:
400, 500, 600. See `reverse-engineering/notes/gameplay.md` (T081).

## Implementer report

## Review
