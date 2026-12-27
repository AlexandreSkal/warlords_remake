---
id: T537
title: Day and night of six minutes, rain and storms, chosen in the panel of the match
status: review
implementer: claude
reviewer: claude
branch: claude/T537-day-night-rain
depends_on: [T530]
area: [gameplay]
scope: [unreal/**, content/mechanics/weather-modifier.json, content/mechanics-map/weather.json, content/effects/weather.json, tasks/T537-day-night-rain.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Try F10 in a match (F6 day and night, F5 weather) and say whether night, rain and lightning look right.
---

## Goal

The owner (2026-12-27): day and night in the game, six minutes each, and a panel to switch between day, night and rain.
As in Warlords Battlecry 2, rain may be light or heavy by chance; the heavy one has lightning that makes the screen flash.

## Requirements

1. The clock of the match turns day into night and back, six minutes each (`mechanics/weather-modifier`).
2. In the panel of F10, by button and by key: by turns, day or night (F6); fine, rainy, light or storm (F5).
3. Rainy draws light rain or a storm by chance, and again every 100 s of play. A storm throws lightning.
4. Combat by race as in WBC2, decided in T248 and to be built with the light (`mechanics-map/weather.json`).
5. By day in fine weather the map looks as before. The choice is kept for the next match, never by unattended runs.

## Acceptance checks

- [x] Tests that failed before the change and pass after it.
- [x] All `Warlords.Game` tests pass.
- [x] Pictures of day, night, light rain, storm and a flash, by real clicks and keys.

## Implementer report

- `Game/Weather/UWarWeather`: clock, choice, chance, Combat by race, and the look. The panel of T530 has two more rows.
- Red first, without the hook in combat and without the keys: `Weather.Race` and `Hud.Screen.Try` failed. After: all of
  `Warlords.Game` and `Warlords.RTS*` pass, run in parts. `Base.StepAside.Rest` failed once from two editors writing
  one cache file, and passed alone.
- True clicks on the buttons and keys, on L_Match and L_Westeros. Pictures: `~/Projects/warlords-media/tests/t537/`.
- F5 no longer shows the cost of the shaders of the engine (`DefaultInput.ini`).
- Not built: sound, rain that begins by itself, the 5 Combat more of Shadows at night. Not for matches over a network.

## Review

Own review only; no independent critic ran.
