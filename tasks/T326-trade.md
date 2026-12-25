---
id: T326
title: Trade one resource for another
status: in-progress
implementer: claude
reviewer: codex
branch: claude/T326-trade
depends_on: [T248]
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/Economy/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Buildings/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Hud/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Computer/**, content/mechanics/**, content/mechanics-map/economy.json]
validation: [unit, manual]
critics: [critic-gameplay]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

The player and the computer turn spare crystal and stone into what they lack.

## Context

Card `economy/trade`: a trading building changes any amount of one resource
into another at 50%, 66% with the hero's Trading ability. In WBC2 Dwarves need
no Trade research at the Trading Post (program 0x4c98f0); other races do
(T248, 45).

## Requirements

1. Command `trade` (server side, checked): own finished Trading Post, from, to,
   amount; rate and the race rule in a `content/mechanics` file. Never above the
   stock limit: say what happens to the rest and do not lose it silently.
2. The Trading Post panel lets the player choose both resources and an amount,
   by click and by key, and shows what comes out.
3. As the research does nothing for Dwarves, do not offer it to them for 500 of
   everything. Keep it in the data.
4. The computer builds a Trading Post when it pays, and trades what piles up;
   never what it is saving for. The hero's ability: a hook, if abilities are missing.
5. The match record (T279) notes trades.

## Acceptance checks

- [ ] Tests of the rule, the panel (click and key) and the computer failed before and pass after.
- [ ] Matches of two computers with the same seeds before and after: ended, length, spare stock.

## Implementer report

## Review
