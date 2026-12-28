---
id: T573
title: Rain under the music, thunder that is heard
status: review
implementer: claude
reviewer: claude
branch: claude/T573-weather-mix
depends_on: [T558]
area: [gameplay]
scope: [unreal/scripts/**, unreal/NOTES.md, content/effects/weather.json, content/effects/weather-sounds.json, tasks/T573-weather-mix.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: In a match press F10, choose Storm. Say whether the music stays clear and each flash has its thunder.
---

## Goal

The owner (2026-12-27): the rain is rather loud and almost covers the music, and in Storm no thunder is heard at the flashes.

## Findings

- The thunders were played, ours and those of WBC2 (the owner's match had WBC2 chosen): recorded and logged. They were
  lost in the mix. The owner hears the game through a television, which gives hardly anything below 180 Hz, and thunder
  is mostly below that: far ones came out as loud as the rain or lower, and up to 4 s after the flash.
- By the same measure the rain was as loud as the music.

## Implementer report

- Loudness is now measured as small speakers give it (`heard()` in `make_weather_sounds.py`). In a match: music near -26 dB,
  light rain -36, storm -33, near thunder -15, far -18. The script stops when the mix does not fit.
- Other cuts for the near thunders, that begin with a crack, and deep bass taken out. Half of the flashes are near
  (was 40%); near thunder comes after 0.25 to 0.6 s, far after 0.9 to 2.2 s.
- WBC2's are brought to the same loudness by the same script; the importer only imports.
- Recorded with music, both choices: music and rain near -27, each thunder rises to -18 (ours), -20 (WBC2).
  `~/Projects/warlords-media/tests/t573/storm-with-music.mp3`.

## Review

Own review only; no independent critic ran. No agent can hear.
