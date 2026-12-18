---
id: T095
title: Convert enemy buildings; only own-race buildings work
status: todo
implementer: claude
reviewer: codex
branch: codex/T095-convert-buildings
depends_on: [T094]
area: [simulation, gameplay]
scope: [simulation/**, bridge/**, game/**, content/prototype/**]
validation: [unit, manual]
critics: [critic-architecture, critic-gameplay, critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-17: attacking bases uses one mechanic for every building. If
you convert it, it is yours. A Human that converts a red building owns it.
You can only use buildings of the race you play: a converted building of
another race is yours (the enemy loses it) but trains and researches nothing.
Mines and Common temples (T094) are usable by every race.

## Context

Both sides are Human today, so captured red buildings are usable. The race
rule must exist in the data now, for when other races arrive: every building
carries its race; mines and temples carry none.

## Requirements

1. Hero and Palace convert enemy buildings within reach, Palace included,
   with the same order, button and key as mines. Conversion stops on a new
   order. Record the time used and mark it as a guess (WBC2 time unknown).
2. The converted building changes team with its hit points; its queue is
   cancelled and refunded to nobody. Garrisons inside are ejected.
3. A building of the player's race works fully for the new owner. A building
   of another race only counts as owned: no buttons, no production, no
   research (test it with a fake second race in the test data).
4. Losing the last Palace by conversion counts like losing it by destruction
   for victory and defeat.
5. Red converts the player's buildings too, within what it has explored.
6. Fog shows the last seen owner of a building.

## Acceptance checks

- Simulation tests that fail first, one per rule above.
- Convert a building by button and by key in `game/economy_test.gd`.
- `game/verify.sh` passes; check on screen.

## Implementer report

## Review
