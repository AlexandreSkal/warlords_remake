---
id: T113
title: Unlimited recruit queue and repeating production cycles
status: todo
implementer: claude
reviewer: claude
branch: claude/T113-production-queue
depends_on: [T112]
area: [gameplay]
scope: [simulation/**, bridge/**, game/**]
validation: [unit, manual]
critics: [critic-gameplay, critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-18 (Claude session). Recruiting stops at five queued units (`site.queued() >= 5` in
`simulation/world.hpp`). The owner wants to queue as many as he likes, and a
WBC2-style repeat: mark White Mage, Red Mage and Black Mage as repeating and
the building keeps producing White, Red, Black, White, Red, Black...

## Requirements

1. Look up how WBC2 repeat/continuous production works (decompiled code,
   Help/cfg text or a scripted session); record it in reverse-engineering/notes.
2. Remove the five-unit cap (keep a sane technical limit, documented).
3. Repeat toggle per unit type in a building; repeating types are produced in
   the order they were marked, cycling while resources allow; the queue panel
   shows the cycle. Payment keeps the current rule (say which in the report).
4. Click and key coverage in game/economy_test.gd (AGENTS.md rule).

## Acceptance checks

- [ ] Test: queue 12 units in one building.
- [ ] Test: White, Red, Black on repeat come out W, R, B, W, R, B.
- [ ] Test: turning repeat off stops after the current unit.

## Implementer report

## Review
