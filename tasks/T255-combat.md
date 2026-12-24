---
id: T255
title: Combat in Unreal
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T255-combat
depends_on: [T252]
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/Combat/**, content/mechanics/**]
validation: [unit]
critics: [critic-gameplay, critic-architecture]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Fighting between units, buildings and mines.
Part of the first playable match, Dwarves against Dwarves (T248).

## Requirements

1. Attack, attack-move, hold, patrol, guard; choice of targets; retaliation.
2. Melee and missile rolls, armour, high ground, range, blow rate, splash.
3. Blows and shots that can be seen; terror and the other special effects.
4. The RuneLord's spells when the first five parts stand.

## Acceptance checks

- [ ] Automation tests written first, one behaviour at a time, all green.
- [ ] The cards of `content/mechanics-map/` say what is in Unreal.

## Implementer report

## Review
