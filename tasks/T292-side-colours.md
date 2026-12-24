---
id: T292
title: Every side wears its own colour in every kind of match, and so does the ring of the Citadel
status: done
implementer: claude
reviewer: claude
branch: claude/T292-side-colours
depends_on: [T278, T284]
area: [art, gameplay]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/**, unreal/scripts/ue/import_building.py, unreal/NOTES.md, unreal/captures/**, tasks/T292-side-colours.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-24: paint the iron ring of the Citadel in the colour of its
side; and red units still wore blue in the game he had open.

## Context

He had the arena (T277) open from `warlords-play`: code and `M_LightUnit` of
before T278. And T278 had a hole: only `AWarGameMode::Found` chose the cloth, so
the arena and `warlords.Battle`, which make sides themselves, kept the blue.

## Requirements

1. A side has its colour and its cloth from the moment it is made, whoever makes it.
2. The ring takes the colour of the side; the blue one looks as before; rivets and rust stay.

## Acceptance checks

- [x] A test that fails before: sides made with `AddSide` alone dress their units.
- [x] A picture of the units in red and in blue, and of both Citadels.

## Implementer report

- The table of colours moved from `AWarGameMode::Dress` to `AWarSide::Dress`, which
  `UWarMatch::AddSide` calls. The ring is found by its place in the picture (`RING`).
- Failed before, passes after: `Warlords.Game.Base.Colours` (seven unit types).
- `Warlords.Game.Economy.Way` failed once with many editors running and passed four
  times after (three here, one on `main`): it waits for the nav mesh in real time.
- Picture: `unreal/captures/t292-side-colours.jpg` (made with `warlords.Battle`). The
  Dwarf Runner is only covered by the test. No independent reviewer ran.
