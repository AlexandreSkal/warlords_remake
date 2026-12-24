---
id: T256
title: The screen of a match in Unreal
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T256-hud
depends_on: [T252]
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/Hud/**]
validation: [unit]
critics: [critic-gameplay, critic-architecture]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

What the player sees and presses.
Part of the first playable match, Dwarves against Dwarves (T248).

## Requirements

1. Stocks, army, time; the selection with its hits, orders and queue.
2. Buttons with keys, prices and reasons for every order, building, unit and
   research; the building ghost on the visible grid.
3. Minimap, control groups, messages, bars of hits, victory and defeat.
4. Layout and look of the Classic UI (`content/ui/layout.json`).

## Acceptance checks

- [ ] Automation tests written first, one behaviour at a time, all green.
- [ ] The cards of `content/mechanics-map/` say what is in Unreal.

## Implementer report

## Review
