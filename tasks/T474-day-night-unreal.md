---
id: T474
title: Day and night in the Unreal game
status: blocked
implementer: codex
reviewer: codex
branch: codex/T474-day-night-unreal
depends_on: []
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/**, content/mechanics/**, content/mechanics-map/**, unreal/scripts/**]
validation: [unit, manual]
critics: [critic-gameplay, critic-architecture]
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Say when to start it (backlog)
---

## Goal

Owner, 2026-12-26: what the Godot prototype had and Unreal does not becomes a
task. A match has day and night: the light changes, the screen tells it, and
each race fights better or worse by the hour.

## Context

- Rule: 6 minutes each, set per map (T248, 11); cards `weather/day-night` and
  `weather/race-effects`. WBC2 has no running cycle.
- `content/mechanics/weather-modifier.json` has the Combat table by race, but
  still says 8 and 4 minutes, the prototype's values.
- Dwarf against Dwarf changes nothing in Combat by day or night (the row is 0);
  the light is what will be seen.
- Prototype: `simulation/daynight_test.cpp`, `night()`, `daylight_change()` and
  `combat(id)` in `simulation/world.hpp`, `show_daylight` in `game/main.gd`; T105.
- Read the prototype with `git show godot-final:<file>`; it is a reference, not
  code to copy (T144, T473).

## Requirements

1. A cycle from the start of the match, first day, then night, with the two
   lengths in the mechanic (6 and 6) and a map able to set its own.
2. Sun and sky change softly; units, colours of the sides and fog of war stay
   readable at night, on `L_Match` and `L_Westeros`.
3. The screen shows Day or Night and the time left.
4. The race table changes the Combat of both sides in every blow, at least 1.
5. Rain, weather spells and buildings that change the weather are out.

## Acceptance checks

- [ ] Test: the cycle turns at the configured times; 0 minutes of night is always day.
- [ ] Test: an Orc has +2 Combat by night and 0 by day.
- [ ] Pictures of day and night on both maps, and the cost in a large battle.
- [ ] Values come from `content/`; the cards of the mechanics map get their new
  `unreal` state in the same commit.
- [ ] `unreal/scripts/build_and_test.sh Warlords.Game` passes.

## Implementer report

## Review
