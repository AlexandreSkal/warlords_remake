---
id: T274
title: The computer spends what it earns
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T274-computer-spends
depends_on: [T257, T268]
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/Computer/**, content/mechanics/computer-player.json]
validation: [unit]
critics: [critic-gameplay]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Two computers play a match to its end instead of standing at the stock limit.

## Context

On main, computer against computer: from about 2500 s both sides hold 2500 to
3000 of everything with 15 to 30 soldiers (army 40 of 88) and trade equal
attacks without an end by 2760 s.

## Scope

`Game/Computer/` and `content/mechanics/computer-player.json`.

## Requirements

1. It keeps its stock well under the limit: more producing buildings, better
   units, Citadel levels, the army limit used.
2. It does the researches that help its army.
3. It calls attacks back less often without a reason.
4. It asks `UWarBuildings::Price`, not the `Cost` of the sheet (T268).
5. Values stay in `content/mechanics/computer-player.json`.

## Acceptance checks

- [ ] Automation tests written first, all green.
- [ ] Same seeds before and after: length of the match, stock at 900, 1500 and
      2100 s, soldiers.

## Implementer report

## Review
