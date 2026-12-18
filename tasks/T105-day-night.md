---
id: T105
title: Day and night cycle with race combat modifiers
status: todo
implementer: claude
reviewer: claude
branch: claude/T105-day-night
depends_on: [T101]
area: [gameplay, data]
scope: [simulation/**, bridge/**, game/**, content/mechanics/**, reverse-engineering/notes/**]
validation: [unit, manual]
critics: [critic-gameplay, critic-architecture]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-18 (Claude session, refined with the owner in Q1-Q24). Some units are stronger at night, others by day.

## Context

- `Weather_Effects.txt`: Combat by race for Day, Night, Fine, Rain (e.g. Orc
  +2 night, Undead +2 night, High Elf +1 day, Human -1 night).
- The manual gives no cycle length.

## Requirements

1. Look for the cycle length in WBC2 (executable or an observed session);
   record the finding in `reverse-engineering/notes/gameplay.md`.
2. If none, use 8 minutes of day and 4 of night, editable in the day/night
   mechanic.
3. Apply the race Combat modifiers; show day or night in the UI.

## Acceptance checks

- [ ] Test: an Orc has +2 Combat at night and 0 by day.
- [ ] Test: the cycle switches at the configured times.

## Implementer report

## Review
