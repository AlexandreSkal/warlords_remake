---
id: T558
title: Rain and thunder from real recordings
status: review
implementer: claude
reviewer: claude
branch: claude/T558-weather-real-sounds
depends_on: [T547, T555]
area: [gameplay]
scope: [unreal/**, content/effects/weather.json, content/effects/weather-sounds.json, content/mechanics-map/weather.json, tasks/T558-weather-real-sounds.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Listen to a storm in a match (F10, F5 until Storm). Say whether rain and thunder sound right and are not tiring.
---

## Goal

The owner (2026-12-27): the sound of rain is very bad, the falling water above all, and the thunder is strange. Look for
ready sounds if needed, and none that annoy by repeating.

## Requirements

1. Rain and thunder are real recordings that may be used in a release, with their sources and licences written down.
2. Nobody hears the rain come round: minutes of it, begun at another place each time.
3. More thunders, never the same twice in a row.
4. The voices of units stay above the rain.

## Implementer report

- Why the first ones were bad: made from noise, 17 and 19 seconds long, with much hiss above 2.5 kHz.
- Six recordings in the public domain, listed in `content/effects/weather-sounds.json`: rain by Felix Blume (Mexico) and
  Øivind Weingaarde (Denmark); thunder from Somerset, Krakow, Illinois and the US National Park Service.
- `scripts/make_weather_sounds.py` was rewritten: it fetches them once, checks them and cuts them. Light rain is 180 s and
  storm 150 s, evened out, single loud drops held down; four near and four far thunders.
- `UWarWeather` starts the rain at a random place and picks among four thunders. WBC2 and Off stay in F10 (F4).
- Matches recorded in real time: light rain -34 dB, storm -27, near thunder near -18 in its loudest second, voices -18;
  nothing clips. Recording: `~/Projects/warlords-media/tests/t558/match.mp3`, each sound beside it.
- 185 tests in three parts at once; two failed from editors sharing a cache file and passed alone. `Weather.Sound` caught
  light rain set louder than a storm; corrected and passed.
- One recorded match of four ended with a segmentation fault after the engine had written "Exiting"; not seen again,
  cause not known.

## Review

Own review only; no independent critic ran. Chosen by measurement and spectrogram: no agent can hear.
