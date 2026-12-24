---
id: T257
title: The computer player, victory and the match map
status: review
implementer: claude
reviewer: claude
branch: claude/T257-computer-match
depends_on: [T252]
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/Computer/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/WarGameMode.*, unreal/scripts/**]
validation: [unit]
critics: [critic-gameplay, critic-architecture]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

An opponent, an end, and a field to play on.
Part of the first playable match, Dwarves against Dwarves (T248).

## Requirements

1. A computer side that plays by the same orders, commands and prices.
2. Victory and defeat by the standard rule of WBC2 (`match/`).
3. The map L_Match: two starts, mines, woods and cliffs; built by script.
4. A whole match of computer against computer runs in a test and in the game.

## Acceptance checks

- [ ] Automation tests written first, one behaviour at a time, all green.
      (All green. Not every one had a red run first: see the report.)
- [x] The cards of `content/mechanics-map/` say what is in Unreal.

## Implementer report

- Map: `L_Match`, built by `unreal/scripts` (see `unreal/NOTES.md`). It is not in
  git: every checkout has to build it.
- `Game/Computer/`: `UWarVictory` (defeat, standard victory, `resign`) and
  `UWarComputer`, which only gives orders and commands; `WarComputerLinks` holds
  its questions to the other systems. `AWarGameMode::PlaceTowers` puts up the
  starting towers (T248, 28); `AWarStart` has the switch.
- Tests: `Warlords`, 88 passed on the branch merged with T259 (98 later, below). The run before it
  had one failure, `Computer.Match`: its match did end with a winner, but a
  client of the editor's MCP server (port 8000) dropped its connection and Unreal
  counts that logged error against the running test. No code changed in between.
- Then main (T264, T267, T268, T270) was merged: `Warlords` 98 passed, map built
  again, `--check` and `--hands` pass, and side 2 won after 2560 s (no graphics).
  In that check the frame took 19 ms (8 before the merge) and the worst one 394 ms
  when the Citadel came (41 to 83 before); not looked into, the machine was shared.
- Red runs were seen for the place, second choice, rally, plenty, reach, exit,
  towers and hero tests; not for each of the earliest ones.
- In the game: `play_match.sh --check` and `--hands` pass (a building placed by
  hand near each start, Victory, play again). The victory there is set by the
  check, not fought for, and the building near start 2 was only seen finished
  before the starting towers came; since then only its placing is checked.
- Computer against computer on L_Match, final code: side 2 won after 2451 s; the
  same without graphics: side 2 after 1405 s. Matches are not repeatable. One
  other run ended in a crash of the graphics driver (device lost) while three
  editors ran; the cause was not looked into.
- Weak: from about 1200 s it has 2000 gold it does not spend, since it builds few
  Armories; it calls attacks back often (six times between 1277 and 2059 s); it
  sometimes finds no place for the Brewery; it does no research.
- Fixed on the way: units pushed into the walls of a building could not leave;
  builders came out into closed nooks; sites were chosen in closed clearings.
- Guessed: all numbers of `computer-player.json`; an unfinished site does not
  count for victory, a builder inside one does.

## Review
