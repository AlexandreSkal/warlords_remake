---
id: T283
title: The six levels of the computer
status: done
implementer: claude
reviewer: codex
branch: claude/T283-computer-levels
depends_on: [T275]
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/**, unreal/scripts/**, content/mechanics/**, content/mechanics-map/**]
validation: [unit, manual]
critics: [critic-gameplay]
max_attempts: 1
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-24: "implementa agora os seis níveis de dificuldade do computador".
The player chooses how strong the computer is.

## Context

`mechanics-map/match.json`, card `ai-levels`; more places that read the level
were found for this task (notes of `content/mechanics/computer-levels.json`).

## Requirements

1. Squire, Knight, Lord, Prince, Warlord, Emperor, all values in
   `content/mechanics/computer-levels.json`.
2. Before a match the player chooses one, by click or key; the last is offered first.
3. `L_Match?Level=lord` skips the question; `?Level2=` is for one side.
4. A computer without a level plays as before, so that measurements stay comparable.

Out: levels for each of several computers on the screen; personalities.

## Acceptance checks

- [x] Tests that failed before the change and pass after it.
- [x] True clicks choose a level in the game.
- [x] Emperor against Squire, computers only: the Emperor wins.

## Implementer report

- `Computer/WarComputerLevel`: the values of a level and `UWarLevelChoice`, which
  asks before the match. `AWarSide::Level` names the level; prices, army limit,
  research, towers, mana, hero, experience, attacks and repairs read it.
- `AWarGameMode` puts the player on the map, asks, then puts the computer there.
  The last answer is kept in `GameUserSettings.ini` and offered with Enter.
- Matches record the level (T279) and the Hub shows it.
- Two values are not those of WBC2, where they look like mistakes: an Emperor
  pays as a Warlord (WBC2: 150%); a Squire repairs as seldom as a Knight (WBC2:
  always).
- `0x4f6900` gives 15 to 1 s by level, but nothing uses its result: left out.
- Checks: tests failed with stubs first; all 112 `Warlords.Game` tests, 294 Hub
  tests, Hub browser tests of matches and map, content validation; `--level`,
  `--hands` and `check_hud.sh` with true clicks.

Matches of two computers, 2400 s at most, few and by chance:

- Emperor beat Squire 2 of 2 and Knight beat Squire 2 of 2, from both sides.
- Prince was ahead of Lord 2 of 2, Warlord of Prince 2 of 2, from both sides.
- Lord against Knight: 3 to 5, no difference shown.
- From side 1 the Emperor lost to or fell behind a Lord 3 of 3, a Knight 1 of 2,
  a Warlord 1 of 1. From side 2 he won or was ahead 5 of 5.
- Side 2 has a large advantage, also without levels and before this task (T279:
  6 of 7). The player's enemy is always side 2. Its cause is not known.
- The same `-WarSeed` does not always give the same match, also before this task.

No match played by hand. No independent reviewer or critic ran.

## Review
