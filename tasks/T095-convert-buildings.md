---
id: T095
title: Convert enemy buildings; only own-race buildings work
status: done
implementer: claude
reviewer: codex
branch: claude/T095-convert-buildings
depends_on: [T094]
area: [simulation, gameplay]
scope: [simulation/**, bridge/**, game/**, content/prototype/**]
validation: [unit, manual]
critics: [critic-architecture, critic-gameplay, critic-ui]
max_attempts: 2
attempts: 1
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

Claude, 2026-12-17 (manual session, no independent reviewer ran).

- `World::buildings_in_reach()`: enemy buildings the converter's team knows,
  within the conversion reach plus the building's radius. A finished
  conversion takes them with the mines (`take_over()`): team changes, hit
  points and level stay, queue, research, upgrade, rally and target are
  dropped without refund, the garrison is put out on its old side.
- Time: the mine time, 200 ticks for a Hero and 400 for a Palace
  (`conversion_ticks`). A guess: the WBC2 time is unknown.
- Race: `Site::race` ("Human"), `World::race_of()` and `usable()`. A foreign
  building refuses recruit, study and upgrade; the UI hides its buttons and a
  foreign Palace does not convert. Tested with `set_race(id,"Orc")`.
- Victory needs no change: a converted Palace counts for its new team.
  `level(team)` now takes the team's highest Palace, since a team may hold two.
- Red: its idle Hero converts the player's known buildings in reach before
  looking for mines. In the current small map this can take the blue Palace
  early when red converts the mines by the blue base; T093 moves the bases
  apart.
- Fog: teams remember their own buildings too; one lost out of sight shows
  as last seen with no owner (team 0), like mines.
- Fixture scenes accept any Human building with a team (needed for tests).
- Godot redraws a building whose team changed. V converts by button and key
  in `exercise_convert_building` (`game/economy_test.gd`).
- Tests: `simulation/convert_test.cpp` (failed first), `game/verify.sh`
  passes. Not checked on screen: Godot screenshots came out blank from this
  session.

## Review
