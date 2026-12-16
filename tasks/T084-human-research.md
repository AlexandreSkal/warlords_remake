---
id: T084
title: Human research and the Market
status: todo
implementer: codex
reviewer: codex
branch: codex/T084-human-research
depends_on: [T082, T085]
area: [simulation, gameplay]
scope: [game/**, simulation/**, bridge/**]
validation: [unit, manual]
critics: [critic-architecture, critic-gameplay, critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Human buildings offer their WBC2 research, and the Market gets its income skills.

## Context

Left out of T083. Data: `Building.cfg`, side H, in the reference. Mine income is
added in `World::harvest()`, with the rate in `Deposit::rate()` (T082).

## Implementer report

## Review
