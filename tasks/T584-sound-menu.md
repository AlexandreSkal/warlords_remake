---
id: T584
title: Sound menu, a volume for each kind of sound
status: review
implementer: claude
reviewer: claude
branch: claude/T584-sound-menu
depends_on: [T577]
area: [gameplay]
scope: [unreal/**, content/mechanics-map/weather.json, tasks/T584-sound-menu.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Press F9 in a match, set the volumes to your taste, and say whether other kinds of sound are missing.
---

## Goal

The owner (2026-12-27): instead of asking for each volume, a sound menu to set music, attacks, rain and whatever else there is.

## Requirements

1. A slider for each kind of sound the game has, and one for all; heard while it is moved; kept for the next match.
2. By mouse and by keys, in the match, from the pause menu and from the start menu.
3. A new kind of sound enters the panel with one line.

## Implementer report

- `Game/Sound/WarVolume`: Everything, Music, Voices of the units, Rain, Thunder. Whoever plays a sound multiplies it by
  `War::Loudness(kind)`. The mix of T573 and T577 is where the sliders stand at first (100, 50, 100, 50, 70), so that
  music and rain can also be made louder; 100 is as far as the recordings go without distortion.
- F9 opens the panel (`SWarSoundPanel.cpp`), also from the pause menu and the start menu. Arrows choose and change,
  0 sets all back. Rain, thunder and voices let a sample be heard. Music on/off (F3), next piece (F2) and whose
  rain and thunder (F4) moved here from the panel of F10.
- The music no longer steps back for voices that are switched off.
- F9 took a picture of the screen in the engine; not any more.
- **There are no sounds of attacks, blows or buildings in the game yet**, so there is no slider for them: a dead one
  would mislead. When they are made, they need one line in `EWarVolume` and one in its table.

## Acceptance checks

- [x] `Sound.Volume`, `Sound.Heard` failed with `War::Loudness` returning 1, and pass now; `Sound.Sample`, `Hud.Screen.Sound`.
- [x] True mouse in a match without a window: slider dragged, buttons, keys; pictures in `~/Projects/warlords-media/tests/t584/`.
- [ ] Heard by the owner. No agent can hear, and tests run without an audio device.

## Review

Own review only; no independent critic ran.
