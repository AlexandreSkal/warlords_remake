---
id: T279
title: Records of every match, batches of them, and a Hub page that reads them
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T279-match-records
depends_on: [T257]
area: [gameplay, hub]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/Record/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Battle/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/WarBody.cpp, unreal/WarlordsSpike/Source/WarlordsSpike/Game/WarMatch.*, unreal/WarlordsSpike/Source/WarlordsSpike/Game/WarSide.*, unreal/WarlordsSpike/Source/WarlordsSpike/Game/WarGameMode.*, unreal/WarlordsSpike/Source/WarlordsSpike/Game/WarPlayerController.cpp, unreal/scripts/play_matches.sh, unreal/scripts/play_battle.sh, unreal/scripts/ue/build_field_map.py, hub/**]
validation: [unit, e2e]
critics: [critic-gameplay, critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

The owner sees how the game plays without opening it and testing by hand:
computers play in batches, his own matches are kept, and the Hub says what
looks wrong in each (owner, 2026-12-24).

## Requirements

1. The game writes one file for each match, played by hand or by computers:
   stock, army, buildings and losses over time, what each side did, the result.
2. It also writes what smells of a bug: units that do not get on, commands
   refused again and again, warnings and errors, slow frames, a crash.
3. In a match by hand, a key marks a moment ("look at this") with a picture.
4. One command plays N matches of computer against computer, without a window.
5. The Hub lists the matches, shows one with charts, sums up a batch, and lists
   findings by fixed rules. An agent reads the same from the command line.

6. Big battles: a flat map where 2 to 8 armies of any size fight, e.g. 500
   against 500, to watch or without a window (owner, 2026-12-24).

Not here: the arena of small fights for balance (T277), a better computer
(T274), personalities of the computer.

## Acceptance checks

- [ ] Automation tests of the recorder; Hub unit and browser tests.
- [ ] A real batch on L_Match is in the Hub.

## Implementer report

## Review
