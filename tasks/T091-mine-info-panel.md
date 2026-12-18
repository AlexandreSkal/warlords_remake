---
id: T091
title: Move mine details from the map into the selection panel
status: todo
implementer: claude
reviewer: codex
branch: codex/T091-mine-info-panel
depends_on: [T090]
area: [gameplay]
scope: [game/**]
validation: [unit, manual]
critics: [critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-17: text over the mines clutters the screen. Remove it. A mine
shows its details only in our UI, when the player clicks it. The rebuild
countdown is not needed anywhere.

## Context

- `game/economy.gd` `restart()` adds a `Label3D` named `Stock` to every mine;
  `refresh()` fills it with kind, level, stock, "Rebuilding N s", "Run dry",
  Peasants and HP. `display_mine_stock()` copies that text into `status`.
- T090 made a click on a rebuilding mine show "Rebuilding N s". Drop the
  seconds; the panel may say only that the mine is rebuilding.

## Requirements

1. No text drawn over mines in the world (remove the `Stock` label). The mine
   model, its owner colour and the minimap marker stay.
2. Left-click on a mine selects it and shows in the selection panel (bottom
   UI, where units and buildings show their details): kind, level, owner,
   stock left, Peasants inside (x/8, own mines only), HP when damaged, and
   "Run dry" or "Rebuilding" as state. No rebuild seconds.
3. Under fog the panel shows the last observed values, marked as last seen,
   and never leaks live data (keep the T086/T090 rules).
4. Right-click behaviour (Hero converts, Peasants enter) does not change.

## Acceptance checks

- Tests that fail first: no `Label3D` on mines; a viewport click on a mine
  fills the panel; under fog it shows remembered values; no seconds shown for
  a rebuilding mine. Update `game/fog_test.gd` and `game/economy_test.gd`
  where they read the `Stock` label.
- `game/verify.sh` passes; check on screen.

## Implementer report

## Review
