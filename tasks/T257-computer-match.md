---
id: T257
title: The computer player, victory and the match map
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T257-computer-match
depends_on: [T252]
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/Computer/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/WarGameMode.*, unreal/scripts/**]
validation: [unit]
critics: [critic-gameplay, critic-architecture]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

An opponent, an end, and a field to play on.
Part of the first playable match, Dwarves against Dwarves (T248).

## Requirements

1. A computer side that plays by the same orders, commands and prices.
2. Victory and defeat by the standard rule of WBC2 (`match/`).
3. The map L_Match: two starts, mines, woods and cliffs; built by script.
4. A whole match of computer against computer runs in a test and in the game.

## Acceptance checks

- [ ] Automation tests written first, one behaviour at a time, all green.
- [ ] The cards of `content/mechanics-map/` say what is in Unreal.

## Implementer report

## Review
