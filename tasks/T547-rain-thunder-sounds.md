---
id: T547
title: The sound of rain and thunder
status: review
implementer: claude
reviewer: claude
branch: claude/T547-rain-thunder-sounds
depends_on: [T537]
area: [gameplay]
scope: [unreal/**, content/effects/weather.json, content/mechanics-map/weather.json, tasks/T547-rain-thunder-sounds.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: In a match press F10, choose Storm, and compare Ours with WBC2 (F4). Say which sounds better and whether the loudness is right.
---

## Goal

The owner (2026-12-27): make the sounds of rain and thunder.

## Requirements

1. Light rain and storm have a sound each, which comes and goes with the rain that is seen.
2. Every flash of lightning has its thunder: near ones soon and loud, far ones late and dull. Light rain has none.
3. Sounds of our own, made by a script. No agent can hear them, so those of WBC2 can be chosen to compare, or none:
   in the panel of F10, by button and by key (F4). The choice is kept for the next match, never by unattended runs.
4. The voices of units stay above the rain.

## Acceptance checks

- [x] Tests: thunder after each flash, none in light rain, silent when off, the choice by button and key.
- [x] All `Warlords.Game` tests pass.
- [x] The sound of a real match recorded and measured; picture of the panel.

## Implementer report

- `scripts/make_weather_sounds.py` makes the WAV files, tuned to the spectrum of those of WBC2; `ue/import_weather_sounds.py`
  imports both sets. `UWarWeather` plays them; loudness and delays are under `sound` in `content/effects/weather.json`.
- `Hud.Screen.Try` failed before the key was there. The test of the weather itself was written together with its code.
- A match recorded in real time: storm near -26 dB, thunder near -17, light rain near -33, unit voices -18; nothing clips.
  Those of WBC2 are brought to the loudness of ours, for a fair choice. Off is silent.
- After: 189 tests pass, in three parts at once. Two failed once from two editors writing one cache file, and passed alone.
- F4 no longer changes the view mode of the engine (`DefaultInput.ini`).

## Review

Own review only; no independent critic ran. Nobody has listened to the sounds yet.
