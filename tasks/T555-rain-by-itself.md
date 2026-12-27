---
id: T555
title: Rain begins by itself in a match, and covers less of the view
status: review
implementer: claude
reviewer: claude
branch: claude/T555-rain-by-itself
depends_on: [T537, T547]
area: [gameplay]
scope: [unreal/**, content/effects/weather.json, content/mechanics/weather-modifier.json, content/mechanics-map/weather.json, tasks/T555-rain-by-itself.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Play a match, or press F5 in the panel of F10 for Light and Storm, and say whether the rain is calm enough and comes often enough.
---

## Goal

The owner (2026-12-27): let rain begin by itself in normal matches. The drops are too white and clutter the screen; the
effect on the ground is good but there is far too much of it, the whole ground seems to move.

## Requirements

1. In a match the weather is drawn every 100 s of play: fine turns to rain 25% of the time, rain ends 50%; 40% of the rain
   is a storm. The first 100 s are always fine. The three chances are in `mechanics/weather-modifier`.
2. The panel (F10, F5) has By turns (this, the default), Fine, Light and Storm. By turns replaces Rainy.
3. Drops are fewer, thinner and clearer; far fewer rings on the ground. The numbers are in `content/effects/weather.json`.
4. Tests, and the scripts that take pictures, keep fine weather: rain changes Combat.

## Acceptance checks

- [x] Tests that failed before the change and pass after it.
- [x] All `Warlords.Game` tests pass.
- [x] Pictures before and after, near and far, by day and by night; rain seen to come in matches between computers.

## Implementer report

- `Weather.Turns` failed first, then passed. 195 tests pass in three parts; two failed once from two editors writing one
  cache file, and passed alone.
- Pixels that change from one picture to the next, in the same place: storm 19.1% before, 6.1% now; light rain 4.1%, 1.1%.
- Pictures: `~/Projects/warlords-media/tests/t555/`.
- The choice is kept under a new name (`Weather`), so every player starts with By turns.

## Review

Own review only; no independent critic ran.
