---
id: T103
title: Right-click attacks enemy mines; HP bars appear only when damaged
status: todo
implementer: claude
reviewer: claude
branch: claude/T103-attack-mines-hp-bars
depends_on: [T102]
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

Owner, 2026-12-18 (Claude session, refined with the owner in Q1-Q24). Mines behave like other buildings, and the screen stays clean.

## Requirements

1. Right-click on an enemy mine with units selected is an attack order.
2. For everything with HP (units, buildings, mines, temples): the bar is
   hidden at full HP, appears on the first damage and hides again when
   healing or repair restores full HP. The selection panel always shows HP.

## Acceptance checks

- [ ] Test: right-click on an enemy mine queues an attack.
- [ ] Test: bar hidden at full HP, shown after damage, hidden after repair.

## Implementer report

## Review
