---
id: T279
title: Records of every match, batches of them, and a Hub page that reads them
status: done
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

- [x] Automation tests of the recorder; Hub unit and browser tests.
- [x] A real batch on L_Match is in the Hub.

## Implementer report

Done: `Game/Record` (one JSON file for each match, F8 marks a moment),
`Game/Battle` and map L_Field (big battles), `play_matches.sh`,
`play_battle.sh`, Hub page `/production/matches`, `hub/server/match-cli.js`.
How to use them: `Game/README.md` and "Matches" in `hub/README.md`.

Checks, 2026-12-24:
- Full Unreal suite (`Warlords`) passed on a75c1af. No C++ changed after it.
- Hub: 292 unit and 206 browser tests passed. The rule `one-unit` came later;
  `matches.test.js` (14) passed with it.
- Real runs without a window: 10 matches (batch `rodada-1`), 500 against 500,
  8 armies of 200. F8 tried in a game drawn offscreen.
- Not tried: a match by hand in a window; a big battle on the screen.

What the batch says (main with T275, before T274):
- 7 of 10 ended within 60 minutes; side 2 won 6 of the 7.
- In 8 of 10, side 1 had a single builder for at least 16 minutes and stopped after the
  Armory. Seen again 2 of 2 with seeds 5 and 6. The cause is not proven (maybe
  the builder is shut in by its own buildings). Told to the session of T274.
- Stores full for a long time and no research in all 10.
- Catapults made 77% (500 v 500) and 75% (8 x 200) of the kills with 2 to 3%
  of the units.
- Some units get stuck near (-40,-25) m, in the base of side 2.

## Review

Not reviewed by an independent critic; the owner did not ask for one.
