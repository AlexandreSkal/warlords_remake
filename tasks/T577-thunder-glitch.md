---
id: T577
title: Clean thunder, rain 5% quieter
status: review
implementer: claude
reviewer: claude
branch: claude/T577-thunder-glitch
depends_on: [T573]
area: [gameplay]
scope: [unreal/**, content/effects/weather.json, content/effects/weather-sounds.json, tasks/T577-thunder-glitch.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Play a storm (F10, Storm). Say whether the thunder is clean now.
---

## Goal

The owner (2026-12-27): the rain is better, but in Storm the thunder glitches; and 5% less rain.

## Findings

- T573 held the peaks of thunder with a gain that followed each deep wave: up to 9 dB in 10 ms, heard as crackle and
  tremble. Those of WBC2, which the owner had chosen, went through the same.
- Each thunder was read from the disk at its flash, and rolled over the one before.
- `near-2` was cut from a place where the recorder itself had clipped.

## Implementer report

- `eased()` in `make_weather_sounds.py`: the gain takes a sixth of a second to change, about 2 dB in 10 ms at most.
- `UWarWeather::Load` brings the sounds into memory at the start and when the choice changes; a new thunder fades out the one before.
- Rain x 0.95. Near thunder is 1 to 2 dB quieter than before.
- Recorded matches: the thunders were compared with their files: likeness 0.87 to 0.97 of 1 (first cuts, rain over them).
- No unit test covers the sound itself: tests run without an audio device.
- The recording script (`check_voices.sh`) sometimes crashes after "Tearing down SDL", when all is closed; matches in a window do not.

## Review

Own review only; no independent critic ran. No agent can hear.
