---
id: T105
title: Day and night cycle with race combat modifiers
status: done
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

- [x] Test: an Orc has +2 Combat at night and 0 by day.
- [x] Test: the cycle switches at the configured times.

## Implementer report

Claude, 2026-12-18 (manual session), branch `claude/T105-day-night`.

Research (`reverse-engineering/notes/gameplay.md`, "Day, night and weather"):
WBC2 has an hour clock (world `+0x2b5f7`, advanced by `0x493950`), but its
enable flag `+0x2b5f6` is only ever written 0 (init `0x490ee0`, end of fade
`0x4933d0`) or restored from a save game (`0x495f20`). Matches start by day;
day and night change only through spells (Sunshine, Darkstorm, Change
Weather, Light/Darkness) and scenario events. No cycle length exists, so the
owner default applies: 8 minutes of day, 4 of night. `0x512a20` applies the
manual's table through race flags, adds +5 at night to unit `AUXX`, and
keeps Combat at 1 or more.

Changes:

- `content/mechanics/weather-modifier.json`: parameters `day-minutes` (8),
  `night-minutes` (4), `hero-race` ("Human"); status `implemented`; notes.
- `simulation/catalog.hpp`: `Rules::day_ticks/night_ticks` (20 ticks a
  second), `WeatherCombat` per role (built-in: Humans and the Hero -1 at night).
- `simulation/balance.hpp`: reads the mechanic; a unit's Balance `race`
  picks its row (`humans` reads Human; common/neutral have no row). The Hero
  file is race neutral, so `hero-race` names its row.
- `simulation/world.hpp`: `night()`, `daylight_change()`, `combat(id)`.
  `hit()` gives both sides the Day or Night plus Fine modifier, minimum 1.
  Buildings, towers and untyped actors are unchanged.
- `bridge/extension.cpp`: `night()`, `daylight_change()`.
- `game/`: top right panel "Day · night in 8:00" / "Night · day in 4:00";
  night lowers the sun (0.65 to 0.22), tints it and the ambient light blue.
  New `game/daynight_test.gd` in `verify.sh`.

Tests: `simulation/daynight_test.cpp` (`make -C simulation daynight`). Red
first: it did not compile without `day_ticks`, `night()`, `combat()`; the
Godot test failed with "Nonexistent function 'night'". Mutations: without
the modifier in `hit()` the night/day damage assertion fails; a constant sun
energy fails the Godot test. Results: `make -C simulation test` passed;
`game/verify.sh` passed ("Simulation and desktop checks passed");
`node hub/server/schema/cli.js` 0 errors (the existing scene.json warning);
hub `npm test` 151/151.

Gaps and notes for the owner:

- Both sides are Human, so at night both lose 1 and the fight stays even;
  only temple creatures (no race row) gain relatively.
- No weather system: Fine always applies, Rain is loaded but unused.
- Day and night switch at once; WBC2 fades in 4 steps. No spells that
  change the time of day. `AUXX` +5 at night is not modelled.
- The cycle is in minutes of play (20 ticks a second), not reference
  seconds (8 ticks per 3) like other mechanic times.
- Screen capture did not work in this SSH session (the existing match
  capture also fails); lighting was checked by the test only.

## Review

Claude coordinator review: simulation tests and game/verify.sh rerun on pc-gamer, green. Merged. No independent reviewer ran. Finding: WBC2 has no automatic cycle (day/night by spells and scenario events); the 8/4 min cycle is the owner default.
